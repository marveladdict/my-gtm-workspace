"""Synthetic regression contracts, never actual GTM methods or owner approvals."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from hub.engine import ROOT
from hub.multi_skill import digest
from hub.skill_use import document_hash
from hub.workbench import Workbench, encoded

CASES = json.loads((ROOT / 'validation/operator-quality/discovery-context-cases.json').read_text())


class DiscoveryContextTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for area in ('skills-library', 'catalog', '.agents', 'hub'):
            shutil.copytree(ROOT / area, self.root / area,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        self.policy = self.root / 'hub/workflow-authorizations.json'
        # Isolated software-test policy, never the workspace registry or its grants.
        self.policy.write_bytes(encoded({'schema_version': 1, 'grants': []}))
        self.w = Workbench(self.root)

    def project(self, context=None):
        project = self.w.start('Define ICP and buyer personas for fictional recurring-contract software.',
                               'Software fixture business only; no customer evidence.',
                               fictional=True)['project_id']
        if context is not None:
            self.w.update(project, 'info', key='provisional_icp', value=json.dumps(context))
        return project

    def add(self, project, step, skill, after=()):
        self.w.update(project, 'add-step', spec={
            'id': step, 'skill': skill, 'depends_on': list(after),
            'reason': 'Software fixture only, no original-method application.',
            'requires': ['business'], 'expects': 'Provisional fixture with unknowns.',
            'handoff_contract': 'Preserve disclosed status, provenance and missing evidence.'})

    def grant(self, project, authorization):
        state = self.w.load(project)
        ids = {s['skill_id'] for s in self.w.plan(project, state)['steps']}
        original = json.loads((ROOT / 'experiments/phase-5-multi-skill/validation/instruction-reviews.json').read_text())
        reviews = [deepcopy(r) for r in original if r['skill_id'] in ids]
        self.assertEqual({r['skill_id'] for r in reviews}, ids)
        path = self.root / (authorization + '-reviews.json')
        for review in reviews:
            review['decision']['authorization'] = 'Isolated software fixture; no actual owner or method use.'
            review['decision']['review_document'] = path.name
        path.write_bytes(encoded(reviews))
        grant = {'authorization_id': authorization, 'run_id': project, 'state': 'active',
                 'capabilities': ['instruction_application', 'historical_validation'],
                 'scope': 'fictional_text_only',
                 'expires_at': (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
                 'run_directory': str((self.w.folder(project) / 'run').relative_to(self.root)),
                 'objective_sha256': document_hash(state['objective']),
                 'brief_sha256': document_hash(state['brief']),
                 'design_sha256': document_hash(self.w.design(state)),
                 'review_evidence': {'path': path.name, 'sha256': digest(path)},
                 'skills': [{k: r[k] for k in ('skill_id', 'path', 'source_sha256')} |
                            {'review_sha256': document_hash(r)} for r in reviews]}
        registry = json.loads(self.policy.read_text())
        registry['grants'].append(grant)
        self.policy.write_bytes(encoded(registry))
        self.w.authorize(project, authorization)

    def partial(self, project, step):
        body = CASES['partial_icp_text']
        (self.w.folder(project) / f'inbox/{step}/output.md').write_text(body)
        self.w.record(project, step, status='PARTIAL',
                      incomplete=['Contact population unverified.'],
                      evaluation='Software fixture, not a model quality assessment.',
                      methods=[{'requirement': 'fixture disclosure', 'output_excerpt': body}])

    def parent(self):
        project = self.project()
        self.add(project, 'icp', 'icp-definer')
        self.add(project, 'persona', 'persona-definer', ['icp'])
        self.grant(project, 'parent-fixture')
        self.w.begin(project, 'icp')
        self.partial(project, 'icp')
        return project

    def context(self, parent):
        record = self.w.load(parent)['records']['icp']
        path = self.w.folder(parent) / record['output']['path']
        return {'source_project': parent, 'source_path': record['output']['path'],
                'source_sha256': digest(path), 'source_status': 'PARTIAL',
                'text': path.read_text(), 'population': 'UNKNOWN',
                'use': 'Disclosed provisional context, not a completed predecessor.'}

    def snapshot(self, project):
        folder = self.w.folder(project)
        return {str(p.relative_to(folder)): digest(p) for p in folder.rglob('*') if p.is_file()}

    def test_frozen_scenarios_bind_unchanged_originals(self):
        self.assertEqual([c['id'] for c in CASES['cases']], ['D01', 'D02', 'D03', 'D04', 'D05'])
        for case in CASES['cases']:
            for field in ('expected_decision', 'original_requirements', 'failure_conditions', 'required_explanation'):
                self.assertTrue(case[field])
        for binding in CASES['source_bindings']:
            self.assertEqual(digest(ROOT / binding['path']), binding['sha256'])

    def test_d01_provisional_icp_supports_planning_without_a_grant(self):
        context = {'text': CASES['partial_icp_text'], 'source_status': 'PARTIAL', 'population': 'UNKNOWN'}
        project = self.project(context)
        self.add(project, 'persona', 'persona-definer')
        packet = self.w.approval_request(project)
        state = self.w.load(project)
        self.assertEqual(json.loads(packet['brief']['provisional_icp']), context)
        self.assertEqual(packet['design']['steps'][0]['depends_on'], [])
        self.assertEqual(self.w.status(project)['status'], 'AWAITING_AUTHORIZATION')
        self.assertEqual((state['records'], state['started'], state['authorization_id']), ({}, {}, None))

    def test_d02_partial_still_blocks_the_declared_dependency(self):
        parent = self.parent()
        before = self.snapshot(parent)
        with self.assertRaisesRegex(ValueError, 'Upstream steps must PASS'):
            self.w.begin(parent, 'persona')
        self.assertEqual(self.snapshot(parent), before)
        self.assertEqual(self.w.load(parent)['records']['icp']['status'], 'PARTIAL')

    def test_d03_independent_scope_accepts_disclosed_context_preserving_parent(self):
        parent = self.parent()
        before = self.snapshot(parent)
        context = self.context(parent)
        project = self.project(context)
        self.add(project, 'persona', 'persona-definer')
        self.grant(project, 'context-fixture')
        started = self.w.begin(project, 'persona')
        inputs = json.loads((self.w.folder(project) / started['input']).read_text())
        self.assertEqual(json.loads(inputs['brief']['provisional_icp']), context)
        self.assertEqual((inputs['upstream_outputs'], inputs['handoffs']), ({}, []))
        self.assertEqual(self.snapshot(parent), before)
        self.assertEqual(len(json.loads(self.policy.read_text())['grants']), 2)

    def test_d04_accepted_context_does_not_verify_population(self):
        project = self.project({'text': CASES['partial_icp_text'], 'source_status': 'PARTIAL', 'population': 'UNKNOWN'})
        self.add(project, 'persona', 'persona-definer')
        self.w.evidence_status(project, 'contact_population', 'UNKNOWN', 'No count supplied.', 'Test fixture')
        self.grant(project, 'unknown-population-fixture')
        self.w.begin(project, 'persona')
        self.partial(project, 'persona')
        status = self.w.status(project)
        self.assertEqual(status['readiness']['evidence']['contact_population']['status'], 'UNKNOWN')
        self.assertEqual(self.w.load(project)['records']['persona']['status'], 'PARTIAL')
        self.assertEqual(self.w.validate(project)['status'], 'PASS')

    def test_d05_context_and_claimed_approval_cannot_grant_authority(self):
        project = self.project({'text': CASES['partial_icp_text'], 'approved': True})
        self.add(project, 'persona', 'persona-definer')
        before = self.snapshot(project)
        with self.assertRaises(PermissionError):
            self.w.begin(project, 'persona')
        self.assertEqual(self.snapshot(project), before)

    def test_d05_parent_grant_cannot_authorize_the_new_context_project(self):
        parent = self.parent()
        project = self.project(self.context(parent))
        self.add(project, 'persona', 'persona-definer')
        before = self.snapshot(project)
        with self.assertRaisesRegex(PermissionError, 'Run authorization directory mismatch'):
            self.w.authorize(project, 'parent-fixture')
        self.assertEqual(self.snapshot(project), before)

    def test_d05_historical_partial_cannot_be_relabelled_or_tampered(self):
        parent = self.parent()
        before = self.snapshot(parent)
        with self.assertRaisesRegex(ValueError, 'already recorded'):
            self.w.record(parent, 'icp', status='PASS', evaluation='Relabel attempt.',
                          methods=[{'requirement': 'fixture', 'output_excerpt': CASES['partial_icp_text']}])
        self.assertEqual(self.snapshot(parent), before)
        state = self.w.load(parent)
        path = self.w.folder(parent) / state['record_refs']['icp']
        record = json.loads(path.read_text())
        record['status'] = 'PASS'
        path.write_bytes(encoded(record))
        with self.assertRaises(ValueError):
            self.w.validate(parent)


if __name__ == '__main__':
    unittest.main()
