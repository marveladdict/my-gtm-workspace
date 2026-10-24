"""Behavioral checks and tamper tests. They do not certify model reasoning."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from hub.engine import Hub, ROOT
from hub.multi_skill import check_preservation, check_run, digest, ordered, prepare


EVIDENCE = ROOT / 'experiments/phase-5-multi-skill'


class MultiSkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def copied_run(self, n=1):
        root = Path(self.tmp.name) / 'run'
        shutil.copytree(EVIDENCE / f'scenario-{n}', root)
        return root

    def rewrite(self, root, relative, change):
        p = root / relative
        value = json.loads(p.read_text())
        change(value)
        p.write_text(json.dumps(value))

    def test_natural_language_uses_existing_discovery(self):
        root = EVIDENCE / 'scenario-1'
        brief = json.loads((root / 'brief.json').read_text())
        design = json.loads((root / 'design.json').read_text())
        with patch.object(self.hub, 'discover', wraps=self.hub.discover) as discover:
            result = prepare(self.hub, brief['objective'], brief, design)
        self.assertEqual([c.args[0] for c in discover.call_args_list], [brief['objective'], *design['queries']])
        self.assertEqual(result['status'], 'review_required')
        self.assertTrue(all(s['authorization']['status'] == 'required' for s in result['steps']))
        self.assertTrue(all(s['execution_status'] == 'not_executed' for s in result['steps']))

    def test_no_design_does_not_claim_execution(self):
        result = prepare(self.hub, 'Find buyer personas for a fictional CRM tool.')
        self.assertEqual(result['status'], 'awaiting_codex_design')
        self.assertEqual(result['steps'], [])

    def test_different_third_request_requires_review(self):
        request = 'Plan LinkedIn messages and cold-call scripts for a fictional industrial calibration service.'
        design = {'steps': [
            {'id': 'linkedin', 'skill': 'linkedin-sequence', 'depends_on': [], 'reason': 'Draft platform-specific messages.'},
            {'id': 'phone', 'skill': 'cold-call-scripts', 'depends_on': ['linkedin'], 'reason': 'Prepare separate invited phone conversation.'}]}
        plan = prepare(self.hub, request, {'fictional': True}, design)
        self.assertEqual([s['skill'] for s in plan['steps']], ['linkedin-sequence', 'cold-call-scripts'])
        self.assertEqual(plan['status'], 'review_required')

    def test_missing_product_is_reported(self):
        design = {'steps': [{'id': 'icp', 'skill': 'icp-definer', 'depends_on': [], 'requires': ['product', 'pricing'], 'reason': 'Need company fit first.'}]}
        plan = prepare(self.hub, 'Define an ICP for my fictional business.', {'fictional': True}, design)
        self.assertEqual(plan['status'], 'needs_information')
        self.assertEqual(plan['steps'][0]['missing_inputs'], ['product', 'pricing'])

    def test_external_service_blocks_instead_of_running(self):
        design = {'steps': [{'id': 'verify', 'skill': 'ms-verify-email', 'depends_on': [], 'reason': 'Email verification explicitly requested.'}]}
        plan = prepare(self.hub, 'Verify email addresses with a provider.', {'fictional': True}, design)
        self.assertEqual(plan['status'], 'blocked')
        self.assertEqual(plan['steps'][0]['readiness'], 'BLOCKED')
        self.assertTrue(plan['steps'][0]['review']['required_resources'])
        self.assertEqual(plan['external_actions'], [])

    def test_unreturned_skill_cannot_be_injected(self):
        design = {'steps': [{'id': 'x', 'skill': 'icp-definer', 'depends_on': [], 'reason': 'Unrelated injected selection.'}]}
        with self.assertRaisesRegex(ValueError, 'not returned'):
            prepare(self.hub, 'Write a cold call phone script.', {'fictional': True}, design)

    def test_unknown_skill_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unknown skill'):
            prepare(self.hub, 'Define buyer personas.', {'fictional': True}, {'steps': [{'id': 'x', 'skill': 'made-up', 'depends_on': [], 'reason': 'x'}]})

    def test_unfictional_scope_is_blocked(self):
        design = {'steps': [{'id': 'icp', 'skill': 'icp-definer', 'depends_on': [], 'reason': 'Fit.'}]}
        self.assertEqual(prepare(self.hub, 'Define ICP.', {}, design)['status'], 'blocked')

    def test_dependencies_are_sorted_and_invalid_graphs_rejected(self):
        steps = [{'id': 'b', 'depends_on': ['a']}, {'id': 'a', 'depends_on': []}]
        self.assertEqual([s['id'] for s in ordered(steps)], ['a', 'b'])
        for bad in ([{'id': 'a', 'depends_on': ['missing']}],
                    [{'id': 'a', 'depends_on': ['a']}],
                    [{'id': 'a', 'depends_on': []}, {'id': 'a', 'depends_on': []}],
                    [{'id': 'a', 'depends_on': 'b'}]):
            with self.assertRaises(ValueError):
                ordered(bad)

    def test_two_saved_runs_have_distinct_methods_and_real_bindings(self):
        one = check_run(self.hub, EVIDENCE / 'scenario-1')
        two = check_run(self.hub, EVIDENCE / 'scenario-2')
        self.assertEqual((one['applications'], one['handoffs']), (5, 7))
        self.assertEqual((two['applications'], two['handoffs']), (4, 6))
        self.assertEqual(set(one['application_statuses'].values()), {'PASS'})
        self.assertEqual(set(two['application_statuses'].values()), {'PASS'})

    def test_all_imports_catalog_and_native_area_unchanged(self):
        baseline = json.loads((EVIDENCE / 'validation/baseline.json').read_text())
        self.assertEqual(check_preservation(self.hub, baseline)['unchanged_imported_skills'], 158)

    def test_artifact_tamper_rejected(self):
        root = self.copied_run()
        (root / 'applications/icp/output.md').write_text('Unbound replacement')
        with self.assertRaisesRegex(ValueError, 'Artifact hash drift'):
            check_run(self.hub, root)

    def test_missing_handoff_rejected_even_with_updated_input_hash(self):
        root = self.copied_run()
        self.rewrite(root, 'applications/persona/input.json', lambda d: d.update(handoffs=[]))
        self.rewrite(root, 'applications/persona/record.json', lambda d: d['input'].update(sha256=digest(root / 'applications/persona/input.json')))
        with self.assertRaisesRegex(ValueError, 'Every dependency'):
            check_run(self.hub, root)

    def test_downstream_reuse_must_exist_even_if_record_is_rehashed(self):
        root = self.copied_run()
        p = root / 'applications/persona/output.md'
        p.write_text(p.read_text().replace('H1 release ownership transition', 'Unrelated audience'))
        self.rewrite(root, 'applications/persona/record.json', lambda d: d['output'].update(sha256=digest(p)))
        with self.assertRaisesRegex(ValueError, 'Downstream evidence excerpt absent'):
            check_run(self.hub, root)

    def test_external_action_declaration_rejected(self):
        root = self.copied_run()
        self.rewrite(root, 'run.json', lambda d: d.update(external_actions=['send']))
        with self.assertRaisesRegex(ValueError, 'no declared external'):
            check_run(self.hub, root)

    def test_source_snapshot_tamper_rejected(self):
        root = self.copied_run()
        self.rewrite(root, 'plan.json', lambda d: d['steps'][0].update(source_sha256='0' * 64))
        with self.assertRaisesRegex((ValueError, PermissionError), 'snapshot drift'):
            check_run(self.hub, root)

    def test_path_escape_and_symlink_rejected(self):
        for kind in ('escape', 'symlink'):
            with self.subTest(kind=kind):
                root = Path(self.tmp.name) / kind
                shutil.copytree(EVIDENCE / 'scenario-1', root)
                external = Path(self.tmp.name) / 'external.txt'
                external.write_text('not within evidence')
                if kind == 'symlink':
                    (root / 'alias').symlink_to(external)
                path = '../external.txt' if kind == 'escape' else 'alias'
                self.rewrite(root, 'run.json', lambda d: d.update(final_deliverable={'path': path, 'sha256': digest(external)}))
                with self.assertRaises((ValueError, PermissionError)):
                    check_run(self.hub, root)

    def test_additional_yaml_is_bound(self):
        root = self.copied_run()
        (root / 'applications/experiment/experiment.yaml').write_text('winner: invented')
        with self.assertRaisesRegex(ValueError, 'Additional artifact drift'):
            check_run(self.hub, root)

    def test_incomplete_application_cannot_pass(self):
        root = self.copied_run()
        self.rewrite(root, 'applications/icp/record.json', lambda d: d.update(incomplete_requirements=['required method omitted']))
        with self.assertRaisesRegex(ValueError, 'Incomplete requirements'):
            check_run(self.hub, root)

    def test_failed_records_cannot_pad_application_minimum(self):
        root = self.copied_run(2)
        self.rewrite(root, 'applications/offer/record.json', lambda d: d.update(status='BLOCKED'))
        with self.assertRaisesRegex(ValueError, 'Not enough actual'):
            check_run(self.hub, root)

    def test_final_deliverable_requires_every_upstream_output(self):
        root = self.copied_run()
        self.rewrite(root, 'synthesis-input.json', lambda d: d['contributions'].pop())
        self.rewrite(root, 'run.json', lambda d: d['synthesis_input'].update(sha256=digest(root / 'synthesis-input.json')))
        with self.assertRaisesRegex(PermissionError, 'manifest mismatch'):
            check_run(self.hub, root)


if __name__ == '__main__':
    unittest.main()
