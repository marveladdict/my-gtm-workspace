"""Per-run security boundaries; fixtures authorize no real skill application."""
from copy import copy, deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from hub.engine import Hub, ROOT
from hub.multi_skill import check_run, prepare
from hub.skill_use import document_hash, require_capability, require_run_capability


BASE = ROOT / 'experiments/phase-5-multi-skill'


class RunAuthorizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for area in ('skills-library', 'catalog'):
            shutil.copytree(ROOT / area, self.root / area)
        (self.root / 'hub').mkdir()
        shutil.copy(ROOT / 'hub/skill-use-reviews.json', self.root / 'hub/skill-use-reviews.json')
        self.run = self.root / 'fixture-run'
        self.run.mkdir()
        self.brief = {'fictional': True, 'product': 'Invented industrial training service, no real clients.'}
        self.objective = 'Define ICP and buyer personas for a fictional industrial training service.'
        self.design = {'steps': [
            {'id': 'icp', 'skill': 'icp-definer', 'depends_on': [], 'reason': 'Fixture company fit.'},
            {'id': 'persona', 'skill': 'persona-definer', 'depends_on': ['icp'], 'reason': 'Fixture contact roles.'}]}
        reviews = deepcopy(json.loads((BASE / 'validation/instruction-reviews.json').read_text()))
        for review in reviews:
            review['decision']['authorization'] = 'Unit-test fixture for this new run only; no real operations or model application.'
            review['decision']['review_document'] = 'fixture-reviews.json'
        self.review_path = self.root / 'fixture-reviews.json'
        self.review_path.write_text(json.dumps(reviews))
        selected = {'skill-5adafea9f665', 'skill-12d1c653c545'}
        self.grant = {
            'authorization_id': 'fixture-new-run', 'run_id': 'fixture-1', 'state': 'active',
            'capabilities': ['instruction_application'], 'scope': 'fictional_text_only',
            'expires_at': (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            'run_directory': 'fixture-run', 'objective_sha256': document_hash(self.objective),
            'brief_sha256': document_hash(self.brief), 'design_sha256': document_hash(self.design),
            'review_evidence': {'path': 'fixture-reviews.json', 'sha256': hashlib.sha256(self.review_path.read_bytes()).hexdigest()},
            'skills': [{'skill_id': r['skill_id'], 'path': r['path'], 'source_sha256': r['source_sha256'],
                        'review_sha256': document_hash(r)} for r in reviews if r['skill_id'] in selected]}
        self.policy_path = self.root / 'hub/workflow-authorizations.json'
        self.save_policy()

    def save_policy(self):
        self.policy_path.write_text(json.dumps({'schema_version': 1, 'grants': [self.grant]}))

    def require(self, identifier='persona-definer', **override):
        args = {'run_id': 'fixture-1', 'run_dir': self.run, 'objective': self.objective,
                'brief': self.brief, 'design': self.design}
        args.update(override)
        return require_run_capability(self.root, identifier, 'fixture-new-run', **args)

    def test_only_preexisting_standing_approval_remains(self):
        approved = [r['path'] for r in self.hub.skill_use_reviews.values()
                    if r['instruction_application']['decision'] == 'approved']
        self.assertEqual(approved, ['skills-library/gtm-strategy/icp-definer/SKILL.md'])
        audit = json.loads((BASE / 'validation/permission-fix/approval-audit.json').read_text())
        original_icp = next(r['previous'] for r in audit['changes'] if r['skill_id'] == 'skill-5adafea9f665')
        self.assertEqual(self.hub.skill_use_reviews['skill-5adafea9f665']['instruction_application'], original_icp)
        require_capability(ROOT, 'icp-definer', 'instruction_application', fictional=True)
        for slug in ('persona-definer', 'offer-definer', 'trigger-finder', 'campaign-angle-finder', 'experiment-design'):
            with self.subTest(slug=slug), self.assertRaises(PermissionError):
                require_capability(ROOT, slug, 'instruction_application', fictional=True)

    def test_historical_runs_validate_with_no_global_phase5_approvals(self):
        for n, applications, handoffs in ((1, 5, 7), (2, 4, 6)):
            result = check_run(self.hub, BASE / f'scenario-{n}')
            self.assertEqual((result['applications'], result['handoffs']), (applications, handoffs))
            self.assertIn('historical_validation_only', result['authorization'])

    def test_new_workflow_cannot_inherit_historical_or_standing_workflow_permission(self):
        brief = json.loads((BASE / 'scenario-1/brief.json').read_text())
        design = json.loads((BASE / 'scenario-1/design.json').read_text())
        plan = prepare(self.hub, brief['objective'], brief, design)
        self.assertEqual(plan['status'], 'review_required')
        self.assertTrue(all(s['readiness'] == 'REVIEW_REQUIRED' for s in plan['steps']))
        borrowed = prepare(self.hub, brief['objective'], brief, design,
                           authorization_id='phase5-scenario-1-historical', run_id='phase5-scenario-1',
                           run_dir=BASE / 'scenario-1')
        self.assertEqual(borrowed['status'], 'blocked')
        self.assertTrue(all(s['authorization']['status'] == 'rejected' for s in borrowed['steps']))

    def test_new_explicit_review_and_run_grant_can_prepare_workflow(self):
        hub = copy(self.hub)
        hub.root = self.root
        plan = prepare(hub, self.objective, self.brief, self.design,
                       authorization_id='fixture-new-run', run_id='fixture-1', run_dir=self.run)
        self.assertEqual(plan['status'], 'ready_for_codex')
        self.assertTrue(all(s['execution_status'] == 'not_executed' for s in plan['steps']))
        self.assertTrue(all(s['review']['instruction_application']['decision'] == 'approved' for s in plan['steps']))
        self.require()
        with self.assertRaises(PermissionError):
            require_capability(self.root, 'persona-definer', 'instruction_application', fictional=True)

    def test_new_authorized_plan_can_be_archived_and_validated_without_global_promotion(self):
        # Reuse outputs strictly as temporary integrity fixtures, not a claimed
        # new GTM execution. Exercise the successful new-plan/archive transition.
        shutil.copytree(BASE / 'scenario-1', self.run, dirs_exist_ok=True)
        brief = json.loads((self.run / 'brief.json').read_text())
        design = json.loads((self.run / 'design.json').read_text())
        self.grant.update(objective_sha256=document_hash(brief['objective']),
                          brief_sha256=document_hash(brief), design_sha256=document_hash(design))
        reviews = {r['skill_id']: r for r in json.loads(self.review_path.read_text())}
        self.grant['skills'] = [{'skill_id': self.hub.by_slug[s['skill']]['id'],
                                'path': self.hub.by_slug[s['skill']]['path'],
                                'source_sha256': self.hub.by_slug[s['skill']]['content_hash']['value'],
                                'review_sha256': document_hash(reviews[self.hub.by_slug[s['skill']]['id']])}
                               for s in design['steps']]
        self.save_policy()
        hub = copy(self.hub)
        hub.root = self.root
        plan = prepare(hub, brief['objective'], brief, design, authorization_id='fixture-new-run',
                       run_id='fixture-1', run_dir=self.run)
        self.assertEqual(plan['status'], 'ready_for_codex')
        (self.run / 'plan.json').write_text(json.dumps(plan))
        for spec in plan['steps']:
            path = self.run / f"applications/{spec['id']}/record.json"
            record = json.loads(path.read_text())
            record['review'] = spec['review']['instruction_application']
            path.write_text(json.dumps(record))
        (self.run / 'authorization.json').write_text(json.dumps({'authorization_id': 'fixture-new-run', 'run_id': 'fixture-1'}))
        self.grant.update(state='archived', capabilities=['historical_validation'],
                          plan_sha256=hashlib.sha256((self.run / 'plan.json').read_bytes()).hexdigest(),
                          manifest_sha256=hashlib.sha256((self.run / 'run.json').read_bytes()).hexdigest())
        self.save_policy()
        result = check_run(hub, self.run)
        self.assertEqual((result['applications'], result['handoffs']), (5, 7))
        with self.assertRaises(PermissionError):
            require_capability(self.root, 'persona-definer', 'instruction_application', fictional=True)

    def test_unreviewed_skill_cannot_borrow_another_skill_grant(self):
        with self.assertRaisesRegex(PermissionError, 'no registered per-run review'):
            self.require('offer-definer')

    def test_forged_id_or_inline_approval_is_rejected(self):
        for identifier in ('made-up-approval', {'decision': 'approved', 'authorization_id': 'fixture-new-run'}):
            with self.subTest(identifier=identifier), self.assertRaises(PermissionError):
                require_run_capability(self.root, 'persona-definer', identifier,
                                       run_id='fixture-1', run_dir=self.run, objective=self.objective,
                                       brief=self.brief, design=self.design)

    def test_missing_registry_does_not_fall_back_to_standing_permission(self):
        self.policy_path.unlink()
        with self.assertRaises(PermissionError):
            self.require('icp-definer')

    def test_malformed_or_duplicate_registry_rejected(self):
        for value in ([], {'schema_version': 99, 'grants': [self.grant]},
                      {'schema_version': 1, 'grants': [self.grant, self.grant]}):
            self.policy_path.write_text(json.dumps(value))
            with self.subTest(value=value), self.assertRaises(PermissionError):
                self.require()

    def test_mismatched_run_objective_brief_and_design_are_rejected(self):
        changes = [{'run_id': 'another-run'}, {'objective': 'different objective'},
                   {'brief': {**self.brief, 'product': 'Different product'}},
                   {'design': {**self.design, 'queries': ['Different task']}}]
        for change in changes:
            with self.subTest(change=change), self.assertRaisesRegex(PermissionError, 'binding mismatch'):
                self.require(**change)

    def test_copy_cannot_use_live_grant_in_a_different_directory(self):
        other = self.root / 'another-run'
        other.mkdir()
        with self.assertRaisesRegex(PermissionError, 'directory mismatch'):
            self.require(run_dir=other)

    def test_expired_or_unbounded_active_grants_rejected(self):
        for value in ('2020-01-01T00:00:00Z', '2099-01-01', None, 'invalid'):
            self.grant['expires_at'] = value
            self.save_policy()
            with self.subTest(value=value), self.assertRaisesRegex(PermissionError, 'stale'):
                self.require()

    def test_revoked_or_out_of_scope_grants_rejected(self):
        original = deepcopy(self.grant)
        for change in ({'state': 'revoked'}, {'scope': 'real_customer_data'},
                       {'capabilities': ['local_tools']}, {'capabilities': ['external_actions']}):
            self.grant = {**deepcopy(original), **change}
            self.save_policy()
            with self.subTest(change=change), self.assertRaises(PermissionError):
                self.require()
        self.grant = original
        self.save_policy()
        with self.assertRaises(PermissionError):
            self.require(brief={**self.brief, 'fictional': False})
        for purpose in ('local_tools', 'external_actions'):
            with self.assertRaises(PermissionError):
                self.require(purpose=purpose)

    def test_stale_review_file_and_rehashed_forgery_are_rejected(self):
        reviews = json.loads(self.review_path.read_text())
        reviews[0]['decision']['authorization'] = 'Forged authorization text'
        self.review_path.write_text(json.dumps(reviews))
        with self.assertRaisesRegex(PermissionError, 'Stale or forged'):
            self.require('icp-definer')
        self.grant['review_evidence']['sha256'] = hashlib.sha256(self.review_path.read_bytes()).hexdigest()
        self.save_policy()
        with self.assertRaisesRegex(PermissionError, 'identity/hash'):
            self.require('icp-definer')

    def test_mismatched_source_binding_rejected(self):
        binding = next(s for s in self.grant['skills'] if s['skill_id'] == 'skill-12d1c653c545')
        binding['source_sha256'] = '0' * 64
        self.save_policy()
        with self.assertRaisesRegex(PermissionError, 'identity/hash'):
            self.require()

    def test_changed_original_source_rejected(self):
        source = self.root / self.hub.by_slug['persona-definer']['path']
        source.write_text(source.read_text() + '\nChanged test fixture\n')
        with self.assertRaises(ValueError):
            self.require()

    def test_incomplete_review_cannot_be_authorized_by_a_registry_binding(self):
        reviews = json.loads(self.review_path.read_text())
        review = next(r for r in reviews if r['skill_id'] == 'skill-12d1c653c545')
        review['decision']['full_text_review'] = False
        self.review_path.write_text(json.dumps(reviews))
        self.grant['review_evidence']['sha256'] = hashlib.sha256(self.review_path.read_bytes()).hexdigest()
        next(s for s in self.grant['skills'] if s['skill_id'] == review['skill_id'])['review_sha256'] = document_hash(review)
        self.save_policy()
        with self.assertRaisesRegex(PermissionError, 'Incomplete'):
            self.require()

    def test_unreviewed_run_entry_rejected_even_if_hashes_match(self):
        reviews = json.loads(self.review_path.read_text())
        review = next(r for r in reviews if r['skill_id'] == 'skill-12d1c653c545')
        review['decision'] = {'decision': 'review_required'}
        self.review_path.write_text(json.dumps(reviews))
        self.grant['review_evidence']['sha256'] = hashlib.sha256(self.review_path.read_bytes()).hexdigest()
        next(s for s in self.grant['skills'] if s['skill_id'] == review['skill_id'])['review_sha256'] = document_hash(review)
        self.save_policy()
        with self.assertRaisesRegex(PermissionError, 'Incomplete'):
            self.require()

    def test_review_evidence_path_escape_and_symlink_rejected(self):
        original = self.grant['review_evidence']['path']
        for path in ('../outside.json', str(self.review_path)):
            self.grant['review_evidence']['path'] = path
            self.save_policy()
            with self.assertRaises(PermissionError):
                self.require()
        self.grant['review_evidence']['path'] = original
        self.save_policy()
        body = self.review_path.read_bytes()
        self.review_path.unlink()
        target = self.root / 'other-reviews.json'
        target.write_bytes(body)
        self.review_path.symlink_to(target)
        with self.assertRaises(PermissionError):
            self.require()

    def test_forged_historical_receipt_is_rejected(self):
        run = self.root / 'forged-copy'
        shutil.copytree(BASE / 'scenario-1', run)
        receipt = run / 'authorization.json'
        receipt.write_text(json.dumps({'authorization_id': 'phase5-scenario-1-historical', 'run_id': 'new-run'}))
        with self.assertRaisesRegex(PermissionError, 'binding mismatch'):
            check_run(self.hub, run)

    def test_cli_preserves_history_and_refuses_borrowed_authorization(self):
        args = [sys.executable, '-B', str(ROOT / 'scripts/hub.py')]
        checked = subprocess.run(args + ['workflow-check', str(BASE / 'scenario-1'), '--json'], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn('historical_validation_only', json.loads(checked.stdout)['authorization'])
        brief = BASE / 'scenario-1/brief.json'
        objective = json.loads(brief.read_text())['objective']
        planned = subprocess.run(args + ['workflow-plan', objective, '--brief', str(brief),
                                 '--design', str(BASE / 'scenario-1/design.json'),
                                 '--authorization', 'phase5-scenario-1-historical',
                                 '--run-id', 'phase5-scenario-1', '--run-dir', str(BASE / 'scenario-1'), '--json'],
                                 capture_output=True, text=True)
        self.assertEqual(planned.returncode, 0, planned.stderr)
        self.assertEqual(json.loads(planned.stdout)['status'], 'blocked')


if __name__ == '__main__':
    unittest.main()
