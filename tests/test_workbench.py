"""Workbench behavior and adversarial integrity tests, never model execution.

Temporary grants and tiny output strings are software fixtures only. They do not
authorize real imported method application or count as demonstration outputs.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from hub.engine import ROOT
from hub.multi_skill import digest
from hub.skill_use import document_hash
from hub.workbench import Workbench, STATES, encoded


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for area in ('skills-library', 'catalog', '.agents', 'hub'):
            shutil.copytree(ROOT / area, self.root / area)
        self.w = Workbench(self.root)
        self.project = self.w.start('Define ICP and buyer personas for a fictional training business.',
                                    'Invented training offer, no real data.', fictional=True)['project_id']

    def add(self, step='icp', skill='icp-definer', after=None, requires=None):
        return self.w.update(self.project, 'add-step', spec={
            'id': step, 'skill': skill, 'reason': 'Software fixture selection, no actual method application.',
            'depends_on': after or [], 'requires': requires or ['business'],
            'expects': 'Fixture text only.', 'handoff_contract': 'Carry the fixture decision forward.'})

    def grant(self):
        state = self.w.load(self.project)
        ids = {s['skill_id'] for s in self.w.plan(self.project, state)['steps']}
        reviews = deepcopy(json.loads((ROOT / 'experiments/phase-5-multi-skill/validation/instruction-reviews.json').read_text()))
        reviews = [r for r in reviews if r['skill_id'] in ids]
        for r in reviews:
            r['decision']['authorization'] = 'Temporary unit-test fixture only; no model or real operations.'
            r['decision']['review_document'] = 'fixture-reviews.json'
        path = self.root / 'fixture-reviews.json'
        path.write_bytes(json.dumps(reviews).encode())
        grant = {'authorization_id': 'test-only', 'run_id': self.project, 'state': 'active',
            'capabilities': ['instruction_application', 'historical_validation'], 'scope': 'fictional_text_only',
            'expires_at': (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            'run_directory': str((self.w.folder(self.project) / 'run').relative_to(self.root)),
            'objective_sha256': document_hash(state['objective']), 'brief_sha256': document_hash(state['brief']),
            'design_sha256': document_hash(self.w.design(state)),
            'review_evidence': {'path': 'fixture-reviews.json', 'sha256': digest(path)},
            'skills': [{k: r[k] for k in ('skill_id', 'path', 'source_sha256')} | {'review_sha256': document_hash(r)} for r in reviews]}
        self.policy = self.root / 'hub/workflow-authorizations.json'
        self.policy.write_bytes(encoded({'schema_version': 1, 'grants': [grant]}))
        self.w.authorize(self.project, 'test-only')
        return grant

    def output(self, step, body='Fixture decision: narrow segment.'):
        (self.w.folder(self.project) / f'inbox/{step}/output.md').write_text(body)
        return body

    def record(self, step='icp', body='Fixture decision: narrow segment.', **kwargs):
        self.output(step, body)
        return self.w.record(self.project, step, evaluation='Software fixture, not a GTM quality review.',
            methods=[{'requirement': 'fixture evidence', 'output_excerpt': body}], **kwargs)

    def test_plain_english_start_and_uniqueness(self):
        ids = {self.project}
        for _ in range(5):
            ids.add(self.w.start('Define ICP.', 'Invented SaaS.', fictional=True)['project_id'])
        self.assertEqual(len(ids), 6)
        self.assertEqual(self.w.load(self.project)['brief']['business'], 'Invented training offer, no real data.')

    def test_intake_rejects_empty_and_long_requests(self):
        for objective in (' ', 'a' * 2001):
            with self.assertRaises(ValueError):
                self.w.start(objective)

    def test_missing_business_and_fictional_scope(self):
        p = self.w.start('Define ICP.')['project_id']
        self.assertEqual(self.w.status(p)['status'], 'NEEDS_INFORMATION')
        self.w.update(p, 'info', key='business', value='Invented SaaS.')
        self.assertEqual(self.w.status(p)['status'], 'BLOCKED')
        self.w.update(p, 'info', key='fictional', value='true')
        self.assertEqual(self.w.status(p)['status'], 'PLANNED')

    def test_existing_discovery_is_called(self):
        with patch.object(self.w.hub, 'discover', wraps=self.w.hub.discover) as discover:
            result = self.w.discover(self.project)
        self.assertTrue(discover.called)
        self.assertIn('icp-definer', [r['slug'] for r in result['results']])
        self.assertTrue(result['results'][0]['why'])

    def test_contradiction_stops_recommendations_and_begin(self):
        self.w.update(self.project, 'clarify', objective='Write cold emails. Do not write emails.')
        self.assertEqual(self.w.discover(self.project)['results'], [])
        self.assertEqual(self.w.status(self.project)['status'], 'NEEDS_INFORMATION')
        with self.assertRaises(PermissionError):
            self.w.begin(self.project, 'icp')

    def test_constraints_are_included_in_conflict_review(self):
        self.w.update(self.project, 'clarify', objective='Write cold emails.')
        self.w.update(self.project, 'info', key='constraints', value='Do not write emails.')
        self.assertEqual(self.w.status(self.project)['status'], 'NEEDS_INFORMATION')
        self.assertEqual(self.w.discover(self.project)['results'], [])

    def test_required_inputs_and_dependency_order(self):
        self.add(requires=['business', 'pricing'])
        self.assertEqual(self.w.status(self.project)['status'], 'NEEDS_INFORMATION')
        self.w.update(self.project, 'info', key='pricing', value='$10000/year hypothesis')
        self.add('persona', 'persona-definer', ['icp'])
        steps = self.w.status(self.project)['plan']['steps']
        self.assertEqual([s['id'] for s in steps], ['icp', 'persona'])
        self.assertEqual(steps[1]['depends_on'], ['icp'])

    def test_invalid_graph_and_unrelated_skill_fail_without_saving(self):
        before = self.w.load(self.project)['revision']
        with self.assertRaises(ValueError):
            self.add(after=['missing'])
        with self.assertRaises(ValueError):
            self.add(skill='cold-call-scripts')
        self.assertEqual(self.w.load(self.project)['revision'], before)

    def test_no_self_approval_from_brief_or_cli_id(self):
        self.add()
        self.w.update(self.project, 'info', key='approved', value='true')
        self.assertEqual(self.w.status(self.project)['status'], 'AWAITING_AUTHORIZATION')
        with self.assertRaises(PermissionError):
            self.w.authorize(self.project, 'invented-approval')
        with self.assertRaises(PermissionError):
            self.w.begin(self.project, 'icp')

    def test_approval_packet_does_not_mutate_registry(self):
        self.add()
        policy = digest(self.root / 'hub/workflow-authorizations.json')
        packet = self.w.approval_request(self.project)
        self.assertEqual(packet['kind'], 'approval_request_not_authority')
        self.assertEqual(packet['run_id'], self.project)
        self.assertEqual(digest(self.root / 'hub/workflow-authorizations.json'), policy)

    def test_valid_grant_and_exact_codex_handoff(self):
        self.add(); self.grant()
        self.assertEqual(self.w.status(self.project)['status'], 'READY_FOR_CODEX')
        started = self.w.begin(self.project, 'icp')
        body = (self.w.folder(self.project) / started['instructions']).read_text()
        self.assertIn('skills-library/gtm-strategy/icp-definer/SKILL.md', body)
        self.assertIn('SHA-256:', body)
        self.assertIn('mandatory original', body)

    def test_missing_artifact_and_method_excerpt_are_rejected(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        with self.assertRaisesRegex(ValueError, 'Missing'):
            self.w.record(self.project, 'icp', evaluation='Fixture.', methods=[])
        self.output('icp')
        with self.assertRaisesRegex(ValueError, 'exact excerpts'):
            self.w.record(self.project, 'icp', evaluation='Fixture.', methods=[{'requirement':'x','output_excerpt':'absent'}])

    def test_record_and_resume_preserve_actual_artifacts(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp'); self.record()
        w = Workbench(self.root)
        state = w.load(self.project)
        ref = state['records']['icp']['output']
        self.assertEqual((w.folder(self.project) / ref['path']).read_text(), 'Fixture decision: narrow segment.')
        self.assertEqual(w.status(self.project)['completed_steps'], 1)

    def test_handoffs_use_actual_outputs_and_validate_final(self):
        self.add(); self.add('persona', 'persona-definer', ['icp']); self.grant()
        with self.assertRaisesRegex(ValueError, 'Upstream'):
            self.w.begin(self.project, 'persona')
        self.w.begin(self.project, 'icp'); self.record()
        started = self.w.begin(self.project, 'persona')
        inputs = json.loads((self.w.folder(self.project) / started['input']).read_text())
        self.assertEqual(inputs['upstream_outputs']['icp']['text'], 'Fixture decision: narrow segment.')
        self.record('persona', 'Fixture persona uses narrow segment.', uses={'icp': 'narrow segment'})
        self.w.finalize(self.project)
        result = self.w.validate(self.project)
        self.assertEqual(result['workflow']['handoffs'], 1)
        self.assertEqual(result['workflow']['applications'], 2)
        self.assertEqual(self.w.status(self.project)['status'], 'COMPLETED')

    def test_invalid_downstream_binding_rejected(self):
        self.add(); self.add('persona', 'persona-definer', ['icp']); self.grant()
        self.w.begin(self.project, 'icp'); self.record(); self.w.begin(self.project, 'persona')
        with self.assertRaisesRegex(ValueError, 'every upstream'):
            self.record('persona', 'Fixture persona.')
        with self.assertRaisesRegex(ValueError, 'absent'):
            self.record('persona', 'Fixture persona.', uses={'icp': 'Not present'})

    def test_expiry_is_rechecked_when_recording(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        policy = json.loads(self.policy.read_text())
        policy['grants'][0]['expires_at'] = '2000-01-01T00:00:00Z'
        self.policy.write_bytes(encoded(policy))
        with self.assertRaises(PermissionError):
            self.record()
        self.assertEqual(self.w.status(self.project)['status'], 'BLOCKED')

    def test_changed_input_invalidates_authorization(self):
        self.add(); self.grant()
        self.w.update(self.project, 'info', key='business', value='Different invented product.')
        self.assertEqual(self.w.status(self.project)['status'], 'AWAITING_AUTHORIZATION')
        with self.assertRaises(PermissionError):
            self.w.authorize(self.project, 'test-only')

    def test_started_run_inputs_are_immutable(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        with self.assertRaisesRegex(ValueError, 'has started'):
            self.w.update(self.project, 'info', key='business', value='Changed.')

    def test_record_cannot_overwrite_or_precede_begin(self):
        self.add(); self.grant()
        with self.assertRaisesRegex(ValueError, 'Use begin'):
            self.w.record(self.project, 'icp', evaluation='Fixture.', methods=[])
        self.w.begin(self.project, 'icp'); self.record()
        with self.assertRaisesRegex(ValueError, 'already recorded'):
            self.record()

    def test_partial_evaluation_visible_in_export(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        self.record(status='PARTIAL', incomplete=['Fixture missing proof.'])
        self.w.finalize(self.project)
        self.assertEqual(self.w.status(self.project)['status'], 'PARTIAL')
        self.assertIn('Fixture missing proof.', self.w.report(self.project))

    def test_final_strategy_requires_actual_applications(self):
        self.add()
        with self.assertRaisesRegex(ValueError, 'No final strategy'):
            self.w.finalize(self.project)
        path = Path(self.w.export(self.project))
        self.assertFalse((path / 'strategy.md').exists())
        self.assertIn('NONE; no methods applied', (path / 'summary.md').read_text())

    def test_repeated_resume_begin_export_and_finalize_are_idempotent(self):
        self.add(); self.grant()
        self.assertEqual(self.w.begin(self.project, 'icp'), self.w.begin(self.project, 'icp'))
        self.record(); self.w.finalize(self.project)
        before = self.w.load(self.project)['revision']
        self.w.finalize(self.project); self.w.export(self.project); self.w.status(self.project)
        self.assertEqual(before, self.w.load(self.project)['revision'])

    def test_export_before_completion_does_not_hide_later_deliverable(self):
        self.add()
        old = Path(self.w.export(self.project))
        self.grant(); self.w.begin(self.project, 'icp'); self.record(); self.w.finalize(self.project)
        state = self.w.load(self.project)
        self.assertNotEqual(str(old.relative_to(self.w.folder(self.project))), state['export_directory'])
        self.assertTrue((self.w.folder(self.project) / state['export_directory'] / 'strategy.md').is_file())

    def test_path_traversal_and_symlinks_rejected(self):
        for bad in ('../other', '/tmp/x', 'p/../../x', 'UPPER'):
            with self.assertRaises(ValueError):
                self.w.load(bad)
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        target = self.w.folder(self.project) / 'inbox/icp/output.md'
        target.symlink_to(self.root / 'AGENTS.md')
        with self.assertRaisesRegex(ValueError, 'Symlinks'):
            self.record()

    def test_cross_project_output_reference_rejected(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        other = self.w.start('Define ICP.', 'Other invented product.', fictional=True)['project_id']
        target = self.w.folder(other) / 'output.md'; target.write_text('Other project.')
        (self.w.folder(self.project) / 'inbox/icp/output.md').symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'Symlinks'):
            self.w.record(self.project, 'icp', evaluation='Fixture.', methods=[])

    def test_project_artifact_tampering_and_deletion_fail(self):
        self.add(); self.grant(); started = self.w.begin(self.project, 'icp')
        path = self.w.folder(self.project) / started['input']
        original = path.read_bytes(); path.write_text('changed')
        with self.assertRaisesRegex(ValueError, 'hash changed'):
            self.w.load(self.project)
        path.write_bytes(original); path.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            self.w.load(self.project)

    def test_corrupted_pointer_and_state_are_rejected(self):
        folder = self.w.folder(self.project)
        (folder / 'CURRENT').write_text('[]')
        with self.assertRaisesRegex(ValueError, 'JSON object'):
            self.w.load(self.project)
        (folder / 'CURRENT').write_text('{broken')
        with self.assertRaisesRegex(ValueError, 'Cannot read'):
            self.w.load(self.project)

    def test_invalid_state_transition_rejected(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp'); self.record(); self.w.finalize(self.project)
        folder = self.w.folder(self.project)
        state = self.w.load(self.project); state['status'] = 'PLANNED'
        with self.assertRaisesRegex(ValueError, 'Invalid state transition'):
            self.w.commit(folder, state, 'invalid')

    def test_deliverable_and_run_export_tamper_rejected(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp'); self.record(); self.w.finalize(self.project)
        state = self.w.load(self.project)
        p = self.w.folder(self.project) / state['export_directory'] / 'strategy.md'
        original = p.read_bytes(); p.write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Deliverable changed'):
            self.w.validate(self.project)
        p.write_bytes(original)
        (self.w.folder(self.project) / 'run/run.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Run export drift'):
            self.w.validate(self.project)

    def test_unknown_project_friendly_cli_error(self):
        p = subprocess.run(['python3', '-B', str(ROOT / 'scripts/workbench.py'), 'resume', 'p-does-not-exist'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn('Project not found', p.stderr)
        self.assertNotIn('Traceback', p.stderr)

    def test_busy_project_fails_without_overwrite(self):
        folder = self.w.folder(self.project)
        with self.w.locked(folder), self.assertRaisesRegex(ValueError, 'busy'):
            self.add()

    def test_state_vocabulary_and_list_reports_corruption(self):
        self.assertEqual(len(STATES), 9)
        (self.w.folder(self.project) / 'CURRENT').write_text('[]')
        self.assertEqual(self.w.list()[0]['status'], 'FAILED')

    def test_additional_artifacts_are_preserved_and_hash_checked(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp'); self.output('icp')
        extra = self.w.folder(self.project) / 'inbox/icp/plan.yaml'
        extra.write_text('winner: null\n')
        self.w.record(self.project, 'icp', evaluation='Fixture.', methods=[{'requirement': 'fixture', 'output_excerpt': 'narrow segment'}], artifacts=['plan.yaml'])
        state = self.w.load(self.project)
        ref = state['records']['icp']['additional_artifacts'][0]
        self.assertEqual(digest(self.w.folder(self.project) / ref['path']), ref['sha256'])
        (self.w.folder(self.project) / ref['path']).write_text('winner: invented\n')
        with self.assertRaisesRegex(ValueError, 'hash changed'):
            self.w.validate(self.project)

    def test_codex_synthesis_requires_all_contribution_excerpts(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp'); self.record()
        self.w.synthesis(self.project)
        (self.w.folder(self.project) / 'inbox/final/strategy.md').write_text('A fictional narrow segment strategy.')
        with self.assertRaisesRegex(ValueError, 'every output'):
            self.w.finalize(self.project, synthesis=True)
        with self.assertRaisesRegex(ValueError, 'absent'):
            self.w.finalize(self.project, synthesis=True, uses={'icp': 'invented excerpt'})
        self.w.finalize(self.project, synthesis=True, uses={'icp': 'narrow segment'})
        self.assertEqual(self.w.validate(self.project)['workflow']['final_contributions'], 1)

    def test_old_export_tampering_remains_detectable(self):
        self.add(); old = Path(self.w.export(self.project))
        self.w.update(self.project, 'info', key='pricing', value='Fictional price.')
        self.w.export(self.project)
        (old / 'summary.md').write_text('modified history')
        with self.assertRaisesRegex(ValueError, 'Deliverable changed'):
            self.w.load(self.project)

    def test_partial_cannot_claim_pass(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        with self.assertRaisesRegex(ValueError, 'PASS cannot'):
            self.record(incomplete=['missing proof'])
        with self.assertRaisesRegex(ValueError, 'must explain'):
            self.record(status='PARTIAL')

    def test_failed_evaluation_cannot_become_completed_after_export(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        self.record(status='FAIL', incomplete=['Fixture method failure.'])
        self.assertEqual(self.w.status(self.project)['status'], 'FAILED')
        self.w.export(self.project)
        self.assertEqual(self.w.status(self.project)['status'], 'FAILED')

    def test_another_project_cannot_reuse_a_grant(self):
        self.add(); self.grant()
        p = self.w.start('Define ICP and buyer personas for a fictional training business.',
                         'Invented training offer, no real data.', fictional=True)['project_id']
        spec = deepcopy(self.w.load(self.project)['steps'][0])
        self.w.update(p, 'add-step', spec=spec)
        with self.assertRaises(PermissionError):
            self.w.authorize(p, 'test-only')

    def test_long_constraints_have_their_own_limit_and_persist(self):
        p = self.w.start('Define ICP.', 'Invented business.', constraints='offline text ' * 200, fictional=True)['project_id']
        self.assertEqual(self.w.status(p)['status'], 'PLANNED')
        self.assertEqual(Workbench(self.root).load(p)['brief']['constraints'], ('offline text ' * 200).strip())
        with self.assertRaises(ValueError):
            self.w.update(p, 'info', key='constraints', value='a' * 4001)

    def test_control_characters_are_rejected_before_project_creation(self):
        before = len(self.w.list())
        with self.assertRaisesRegex(ValueError, 'control characters'):
            self.w.start('Define ICP.\x1b[2J', 'Invented business.', fictional=True)
        self.assertEqual(len(self.w.list()), before)

    def test_interactive_start_with_closed_input_has_friendly_error(self):
        p = subprocess.run(['python3', '-B', str(ROOT / 'scripts/workbench.py'), 'start'], input='', capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn('Workbench error:', p.stderr)
        self.assertNotIn('Traceback', p.stderr)

    def test_planning_cannot_jump_directly_to_execution_or_completion(self):
        for status in ['IN_PROGRESS', 'COMPLETED', 'PARTIAL', 'READY_FOR_CODEX']:
            state = self.w.load(self.project); state['status'] = status
            with self.assertRaisesRegex(ValueError, 'Invalid state transition'):
                self.w.commit(self.w.folder(self.project), state, 'invalid jump')

    def test_completion_label_requires_actual_records_and_final(self):
        self.add(); self.grant(); self.w.begin(self.project, 'icp')
        state = self.w.load(self.project); state['status'] = 'COMPLETED'
        with self.assertRaisesRegex(ValueError, 'every actual record'):
            self.w.commit(self.w.folder(self.project), state, 'invented completion')


if __name__ == '__main__':
    unittest.main()
