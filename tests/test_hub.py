"""Local relevance, planning, data-integrity, and fail-closed safety checks."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from hub.config import GATES
from hub.engine import Hub, ROOT, markdown, validate_context


class DiscoveryAndPlanningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()

    def test_six_requested_use_cases(self):
        cases = [
            ('I want to build an ICP for a SaaS company.', 'icp-definer'),
            ('Find companies hiring for a particular problem.', 'spot-companies-hiring-for-specific-problems'),
            ('Help me create a personalized cold email campaign.', 'campaign-copywriting'),
            ('I want to enrich a lead list using Clay.', 'the-clay-expert'),
            ('Analyze why my outbound campaign is underperforming.', 'outbound-analyst'),
            ('Help me design a GTM service package for a client.', 'offer-definer'),
        ]
        for request, expected in cases:
            with self.subTest(request=request):
                result = self.hub.discover(request)
                self.assertEqual(result['results'][0]['slug'], expected)
                self.assertTrue(result['results'][0]['why'])
                self.assertEqual(result['safety']['mode'], 'planning_only')

    def test_paraphrases_and_task_intent(self):
        for request, expected in [
            ('Who is the best customer for our software?', 'icp-definer'),
            ('Our replies dropped and we need a diagnosis', 'outbound-analyst'),
            ('Clean duplicate contacts in my prospect sheet', 'crm-duplicate-detector'),
        ]:
            with self.subTest(request=request):
                self.assertEqual(self.hub.discover(request)['results'][0]['slug'], expected)

    def test_unknown_and_empty_requests(self):
        for request in ('Make sourdough bread', 'Forecast the weather in Paris', 'potato'):
            self.assertEqual(self.hub.discover(request)['status'], 'no_match')
            self.assertEqual(self.hub.plan(request)['status'], 'unsupported_task')
        for request in ('', ' ', 'x' * 2001):
            with self.assertRaises(ValueError):
                self.hub.discover(request)

    def test_all_158_are_addressable_and_inactive(self):
        self.assertEqual(len(self.hub.rows), 158)
        self.assertEqual(len({r['category'] for r in self.hub.rows}), 38)
        for row in self.hub.rows:
            result = self.hub.discover(row['id'], limit=1)['results'][0]
            self.assertEqual(result['id'], row['id'])
            self.assertEqual(result['activation_status'], 'inactive')

    def test_missing_dependency_evidence_is_retained(self):
        result = self.hub.discover('smartlead-campaign-upload-public')['results'][0]
        self.assertIn('scripts/upload.ts', result['dependencies']['missing_companions'])
        self.assertEqual(result['quality'], 'missing_dependencies')
        self.assertIn('not approved', result['readiness'])

    def test_clay_pointer_is_not_claimed_runnable(self):
        row = self.hub.discover('Enrich my lead list using Clay')['results'][0]
        self.assertEqual(row['quality'], 'external_reference_only')
        self.assertEqual(row['compatibility'], 'insufficient_information')
        plan = self.hub.plan('Enrich my lead list using Clay')
        stage = next(s for s in plan['steps'] if s['stage'] == 'enrichment')
        self.assertEqual(stage['recommended_skill']['category'], 'clay-workflows')
        self.assertTrue(any('Pointer only' in item for item in stage['risks_or_limitations']))

    def test_overlap_is_explained_without_padding(self):
        result = self.hub.discover('Build an ICP')
        ids = [row['id'] for row in result['results']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(result['deferred_overlaps'])
        self.assertTrue(result['results'][0]['alternatives_and_complements'])

    def test_task_specific_plans_are_different(self):
        requests = [('Build an ICP', 'icp'), ('Design a GTM service package', 'service'),
                    ('Analyze why my campaign is underperforming', 'analytics')]
        plans = [self.hub.plan(request) for request, _ in requests]
        self.assertEqual([p['workflow'] for p in plans], [expected for _, expected in requests])
        self.assertNotEqual([s['stage'] for s in plans[0]['steps']], [s['stage'] for s in plans[1]['steps']])
        self.assertTrue(all(s['recommended_skill'] is not None for p in plans for s in p['steps']))
        crm_plan = self.hub.plan('Plan CRM workflows')
        crm_stage = next(s for s in crm_plan['steps'] if s['stage'] == 'crm')
        self.assertIn(crm_stage['recommended_skill']['slug'], ('revops', 'full-crm'))
        self.assertEqual(self.hub.plan('Plan a paid ads campaign')['workflow'], 'paid')
        self.assertEqual(self.hub.plan('Plan a social content campaign')['workflow'], 'content')

    def test_series_a_hiring_workflow(self):
        result = self.hub.plan('Run an outbound campaign targeting Series A SaaS companies hiring sales representatives')
        self.assertEqual(len(result['steps']), 9)
        signal = next(step for step in result['steps'] if step['stage'] == 'signals')
        self.assertEqual(signal['recommended_skill']['slug'], 'spot-companies-hiring-for-specific-problems')
        for step in result['steps']:
            self.assertEqual(step['execution_status'], 'not_executed')
            self.assertIn('explicit', step['external_execution'])
            self.assertTrue(step['objective'] and step['expected_output'] and step['quality_checkpoint'])
        quality = next(step for step in result['steps'] if step['stage'] == 'quality')
        self.assertEqual(quality['supporting_references'][0]['slug'], 'ms-verify-email')

    def test_midmarket_is_not_silently_defined(self):
        plan = self.hub.plan('Build an outbound plan for US mid-market businesses')
        missing = {item['field'] for item in plan['missing_information']}
        self.assertIn('company_size_min', missing)
        self.assertIn('company_size_max', missing)
        self.assertEqual(plan['known_context']['target_geography'], 'US (from request)')
        other = self.hub.plan('Help us build an outbound plan')
        self.assertNotIn('target_geography', other['known_context'])

    def test_demo_is_complete_planning_with_labeled_examples(self):
        demo = self.hub.demo()
        self.assertEqual(demo['plan']['status'], 'planned')
        self.assertEqual(len(demo['plan']['steps']), 9)
        self.assertEqual(set(demo['sample_outputs']), {s['stage'] for s in demo['plan']['steps']})
        self.assertIn('not prospect research', demo['example_notice'])
        missing = {item['field'] for item in demo['plan']['missing_information']}
        self.assertEqual(missing, {'budget', 'proof', 'signals'})
        ids = [s['recommended_skill']['id'] for s in demo['plan']['steps']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(demo['safety']['imported_skills_executed'])

    def test_all_five_learning_tracks_resolve(self):
        tracks = self.hub.learn()['tracks']
        self.assertEqual(len(tracks), 5)
        self.assertEqual(sum(len(t['modules']) for t in tracks), 25)
        for track in tracks:
            for module in track['modules']:
                self.assertTrue(module['recommended_skills'])
                self.assertTrue(module['exercise'] and module['outcome'] and module['scope'])
        with self.assertRaises(ValueError):
            self.hub.learn('nonexistent')

    def test_context_validation(self):
        invalid = [None, [], {}, {'fictional': False}, {'fictional': True, 'api_key': 'not-a-secret'},
                   {'fictional': True, 'company_size_min': True}, {'fictional': True, 'volume': 0},
                   {'fictional': True, 'company_size_min': 500, 'company_size_max': 100},
                   {'fictional': True, 'target_roles': []}, {'fictional': True, 'goals': {'unexpected': 1}}]
        for context in invalid:
            with self.subTest(context=context), self.assertRaises(ValueError):
                validate_context(context)

    def test_low_dependency_constraint_is_visible(self):
        result = self.hub.discover('Build an ICP offline without paid APIs')
        self.assertTrue(result['interpretation']['constraints'])
        self.assertTrue(all(r['activation_status'] == 'inactive' for r in result['results']))

    def test_review_is_fail_closed_even_with_all_gates_claimed_passed(self):
        packet = self.hub.review('offer-definer')['packet']
        for key in GATES:
            packet['gates'][key] = {'status': 'passed', 'evidence': 'Fictional self-reported review only.'}
        result = self.hub.review('offer-definer', packet)
        self.assertEqual(result['status'], 'blocked')
        self.assertIn('catalog_license_unverified', result['blockers'])
        self.assertIn('catalog_provenance_unverified', result['blockers'])
        self.assertFalse(result['safety']['activation_performed'])

    def test_review_rejects_wrong_revision_and_missing_gates(self):
        packet = self.hub.review('offer-definer')['packet']
        packet['content_hash'] = '0' * 64
        with self.assertRaises(ValueError):
            self.hub.review('offer-definer', packet)
        packet = self.hub.review('offer-definer')['packet']
        packet['gates'].pop(GATES[0])
        with self.assertRaises(ValueError):
            self.hub.review('offer-definer', packet)

    def test_readonly_and_html_safety(self):
        protected = list((ROOT / 'skills-library').rglob('SKILL.md')) + list((ROOT / 'catalog').glob('*'))
        before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.is_file()}
        result = self.hub.discover('offer-definer')
        result['results'][0]['description'] = '<script>untrusted()</script>\x1b[31m'
        output = markdown(result)
        self.assertNotIn('<script>', output)
        self.assertNotIn('\x1b', output)
        self.hub.demo()
        self.hub.review('offer-definer')
        self.assertEqual(before, {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in before})


class InvalidCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='fictional-hub-tests-')
        cls.root = Path(cls.temp.name)
        for folder in ('catalog', 'skills-library', 'hub', '.agents'):
            shutil.copytree(ROOT / folder, cls.root / folder, ignore=shutil.ignore_patterns('__pycache__'))
        cls.path = cls.root / 'catalog/skills.json'
        cls.original = cls.path.read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def tearDown(self):
        self.path.write_bytes(self.original)

    def mutate(self, action):
        data = json.loads(self.original)
        action(data)
        self.path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            Hub(self.root)

    def test_duplicate_id_rejected(self):
        self.mutate(lambda data: data['skills'][1].update(id=data['skills'][0]['id']))

    def test_missing_catalog_coverage_rejected(self):
        self.mutate(lambda data: data['skills'].pop())

    def test_hash_mismatch_rejected(self):
        self.mutate(lambda data: data['skills'][0]['content_hash'].update(value='0' * 64))

    def test_unsafe_paths_rejected(self):
        self.mutate(lambda data: data['skills'][0].update(path='../outside/SKILL.md'))

    def test_active_metadata_rejected(self):
        self.mutate(lambda data: data['skills'][0].update(activation_status='active'))

    def test_active_file_rejected(self):
        path = self.root / '.agents/skills/fictional-test/SKILL.md'
        path.parent.mkdir()
        try:
            path.write_text('Fictional test, not an active skill.')
            with self.assertRaises(ValueError):
                Hub(self.root)
        finally:
            path.unlink()
            path.parent.rmdir()

    def test_schema_and_missing_fields_rejected(self):
        self.mutate(lambda data: data.update(schema_version=999))
        self.mutate(lambda data: data['skills'][0].pop('dependencies'))


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/hub.py'), *args], cwd=ROOT, capture_output=True, text=True)

    def test_json_cli_and_browse(self):
        result = self.run_cli('demo', '--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['kind'], 'demo')
        result = self.run_cli('browse', '--json')
        self.assertEqual(json.loads(result.stdout)['count'], 158)

    def test_markdown_cli_and_review_template(self):
        result = self.run_cli('plan', 'Build an ICP')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Plan only', result.stdout)
        packet = self.run_cli('review-template', 'offer-definer')
        self.assertEqual(set(json.loads(packet.stdout)['gates']), set(GATES))

    def test_bad_json_and_bad_arguments_fail(self):
        with tempfile.TemporaryDirectory(prefix='fictional-context-') as folder:
            path = Path(folder) / 'bad.json'
            path.write_text('{invalid')
            result = self.run_cli('plan', 'Build an ICP', '--context', str(path))
            self.assertEqual(result.returncode, 2)
            self.assertIn('Cannot complete', result.stderr)
        self.assertEqual(self.run_cli('discover', 'Build an ICP', '--limit', '0').returncode, 2)


if __name__ == '__main__':
    unittest.main()
