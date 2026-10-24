"""Policy regressions, not a claim that tests can certify Codex reasoning."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from hub.engine import Hub, ROOT
from hub.pilot import execution_readiness
from hub.skill_use import load_reviews, capability_status, require_capability, report


class InstructionUseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()
        cls.reviews = cls.hub.skill_use_reviews
        cls.icp = cls.reviews['skill-5adafea9f665']

    def test_all_158_have_current_original_evidence_and_scoped_classifications(self):
        self.assertEqual(len(self.reviews), 158)
        self.assertEqual(set(self.reviews), set(self.hub.by_id))
        result = report(self.reviews)
        self.assertEqual(sum(result['classification_counts'].values()), 158)
        for review in self.reviews.values():
            self.assertEqual(hashlib.sha256((ROOT / review['path']).read_bytes()).hexdigest(), review['skill_sha256'])
            self.assertTrue(review['evidence_lines'])
        self.assertEqual(result['classification_counts']['local_complete'], 42)

    def test_original_icp_can_be_applied_without_api_adapter_or_native_install(self):
        require_capability(ROOT, 'icp-definer', 'instruction_application', fictional=True)
        self.assertEqual(self.icp['classification'], 'local_complete')
        self.assertEqual(self.icp['required_resources'], [])
        self.assertEqual(capability_status(self.icp)['instruction_application'], 'approved')
        self.assertEqual(list((ROOT / '.agents/skills').rglob('SKILL.md')), [ROOT / '.agents/skills/fictional-icp-workshop/SKILL.md'])

    def test_instruction_approval_never_grants_tools_external_or_other_scopes(self):
        review = deepcopy(self.icp)
        review['local_tools'] = review['external_actions'] = 'approved'
        for scope in ('local_tools', 'external_actions'):
            with self.subTest(scope=scope), self.assertRaises(PermissionError):
                require_capability(ROOT, 'icp-definer', scope, fictional=True)
            self.assertEqual(capability_status(review)[scope], 'requires_explicit_authorization')
        with self.assertRaises(ValueError):
            require_capability(ROOT, 'icp-definer', 'publish')
        for confirmation in (False, None, 1):
            with self.assertRaises(PermissionError):
                require_capability(ROOT, 'icp-definer', 'instruction_application', fictional=confirmation)

    def test_pointer_missing_companions_and_real_external_work_are_distinct(self):
        expected = {'the-clay-expert': 'installation_pointer',
                    'smartlead-campaign-upload-public': 'missing_resources',
                    'autoresearch': 'external_access_required'}
        for name, classification in expected.items():
            row = self.hub.by_slug[name]
            review = self.reviews[row['id']]
            self.assertEqual(review['classification'], classification)
            with self.assertRaises(PermissionError):
                require_capability(ROOT, name, 'instruction_application', fictional=True)

    def test_potential_local_status_is_not_automatic_approval(self):
        # Use an explicit unreviewed fixture: later individually reviewed uses
        # must not make this policy test depend on the current approval roster.
        other = deepcopy(self.reviews[self.hub.by_slug['offer-definer']['id']])
        other['instruction_application'] = {'decision': 'review_required'}
        self.assertEqual(other['classification'], 'local_complete')
        self.assertEqual(capability_status(other)['instruction_application'], 'review_required')
        with patch('hub.skill_use.load_reviews', return_value={other['skill_id']: other}), self.assertRaises(PermissionError):
            require_capability(ROOT, 'offer-definer', 'instruction_application', fictional=True)

    def test_unknown_license_is_retained_without_claiming_redistribution_rights(self):
        row = self.hub.by_slug['icp-definer']
        self.assertNotEqual(row['provenance_status'], 'verified')
        self.assertNotEqual(row['license']['redistribution_permission'], 'verified')
        self.assertEqual(row['activation_status'], 'inactive')
        self.assertIsNone(row['activation_approval'])
        self.assertIn('do not establish a license', report(self.reviews)['rights_notice'])

    def test_legacy_adapter_stays_blocked_while_markdown_application_is_allowed(self):
        self.assertEqual(execution_readiness(self.hub, 'icp-definer')['status'], 'blocked')
        self.assertEqual(json.loads((ROOT / 'hub/execution-approvals.json').read_text())['approvals'], [])
        described = self.hub.describe(self.hub.by_slug['icp-definer'])
        self.assertIn('application in Codex is approved', described['readiness'])
        self.assertEqual(described['instruction_use']['capabilities']['instruction_application'], 'approved')
        review = self.hub.review('icp-definer')
        self.assertIn('not the decision for private Markdown', review['review_scope'])
        self.assertEqual(review['instruction_use'], described['instruction_use'])

    def test_report_is_readonly_and_does_not_dispatch_model_shell_or_network(self):
        before = (ROOT / 'hub/skill-use-reviews.json').read_bytes()
        with patch('subprocess.run', side_effect=AssertionError('No process dispatch')), patch('os.system', side_effect=AssertionError('No shell')), patch('urllib.request.urlopen', side_effect=AssertionError('No network')):
            fresh = load_reviews(ROOT, self.hub.rows)
            result = report(fresh, 'icp-definer')
            require_capability(ROOT, 'icp-definer', 'instruction_application', fictional=True)
        self.assertEqual(before, (ROOT / 'hub/skill-use-reviews.json').read_bytes())
        self.assertIn('No model, code, or external action', result['notice'])
        with self.assertRaises(ValueError):
            report(self.reviews, "__import__('os').system('forbidden')")

    def test_cli_reports_actual_original_scope_and_does_not_claim_application(self):
        command = [sys.executable, '-B', str(ROOT / 'scripts/hub.py'), 'skill-use']
        result = subprocess.run(command + ['icp-definer', '--json'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data['reviews'][0]['path'], self.icp['path'])
        self.assertEqual(data['reviews'][0]['capabilities']['instruction_application'], 'approved')
        self.assertIn('No model', data['notice'])
        self.assertEqual(subprocess.run(command + ['nonexistent'], cwd=ROOT, capture_output=True).returncode, 2)

    def test_saved_actual_application_has_original_method_and_assumption_boundaries(self):
        text = (ROOT / 'experiments/imported-icp-application/result.md').read_text()
        self.assertIn(self.icp['skill_sha256'], text)
        self.assertIn(self.icp['path'], text)
        scores = re.findall(r'\| [123] \| [ABC] \| (\d) \| (\d) \| (\d) \| (\d) \| (\d+) \|', text)
        self.assertEqual(len(scores), 3)
        for *dimensions, total in scores:
            self.assertTrue(all(1 <= int(value) <= 5 for value in dimensions))
            self.assertEqual(sum(map(int, dimensions)), int(total))
        self.assertEqual(len(re.findall(r'^### ICP [AB]:', text, re.M)), 2)
        for field in ('Firmographics', 'Technographics', 'Trigger events', 'Buyer', 'Core pain', 'Feature mapping', 'Messaging angle', 'Proof hook', 'List-building filters'):
            self.assertGreaterEqual(text.count('**' + field + ':**'), 2)
        self.assertIn('[ASSUMPTION]', text)
        self.assertIn('No customer proof or validated demand', text)
        self.assertIn('no number of matching contacts was established', text)


class ReviewIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='skill-use-review-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / 'skills-library', self.root / 'skills-library')
        (self.root / 'hub').mkdir()
        (self.root / 'catalog').mkdir()
        shutil.copy(ROOT / 'catalog/skills.json', self.root / 'catalog/skills.json')
        self.data = json.loads((ROOT / 'hub/skill-use-reviews.json').read_text())
        self.rows = json.loads((ROOT / 'catalog/skills.json').read_text())['skills']
        self.icp = next(r for r in self.data['reviews'] if r['skill_id'] == 'skill-5adafea9f665')

    def load(self):
        (self.root / 'hub/skill-use-reviews.json').write_text(json.dumps(self.data))
        return load_reviews(self.root, self.rows)

    def test_source_change_and_stale_review_hash_are_rejected(self):
        source = self.root / self.icp['path']
        original = source.read_bytes()
        self.load()
        require_capability(self.root, 'icp-definer', 'instruction_application', fictional=True)
        source.write_bytes(original + b'\nFictional tampering\n')
        with self.assertRaises(ValueError):
            require_capability(self.root, 'icp-definer', 'instruction_application', fictional=True)
        with self.assertRaises(ValueError): self.load()
        source.write_bytes(original)
        self.icp['skill_sha256'] = '0' * 64
        with self.assertRaises(ValueError): self.load()

    def test_duplicate_missing_coverage_and_bad_line_evidence_fail(self):
        original = deepcopy(self.data)
        for change in ('duplicate', 'missing', 'line'):
            self.data = deepcopy(original)
            if change == 'duplicate': self.data['reviews'].append(self.data['reviews'][0])
            elif change == 'missing': self.data['reviews'].pop()
            else: self.data['reviews'][0]['evidence_lines'] = [999999]
            with self.subTest(change=change), self.assertRaises(ValueError): self.load()

    def test_path_substitution_and_symlink_source_are_rejected(self):
        self.icp['path'] = '../outside.md'
        with self.assertRaises(ValueError): self.load()
        self.icp['path'] = 'skills-library/gtm-strategy/icp-definer/SKILL.md'
        source = self.root / self.icp['path']
        target = self.root / 'outside.md'; target.write_bytes(source.read_bytes())
        source.unlink(); source.symlink_to(target)
        with self.assertRaises(ValueError): self.load()

    def test_approval_requires_complete_safe_compatible_and_narrow_review(self):
        decision = self.icp['instruction_application']
        original = deepcopy(decision)
        for field, value in [('full_text_review', False), ('safety', 'pending'), ('compatibility', 'unknown'),
                             ('rights', 'explicit_use_prohibition'), ('authorization', ''), ('scope', 'live_customer_data')]:
            decision.clear(); decision.update(original); decision[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError): self.load()
        decision.clear(); decision.update(original)
        self.icp['classification'] = 'missing_resources'
        with self.assertRaises(ValueError): self.load()


if __name__ == '__main__':
    unittest.main()
