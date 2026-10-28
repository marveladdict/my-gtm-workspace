"""Phase 7.6 software fixtures only. No demonstration or owner authorization."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import test_workbench as fixtures
from hub.workbench import Workbench
from hub.multi_skill import digest
from hub.engine import Hub, ROOT


class UsabilityTests(unittest.TestCase):
    setUp=fixtures.WorkbenchTests.setUp
    add=fixtures.WorkbenchTests.add
    grant=fixtures.WorkbenchTests.grant
    output=fixtures.WorkbenchTests.output
    record=fixtures.WorkbenchTests.record

    def begun(self):
        self.add(); self.grant(); self.w.begin(self.project,'icp')

    def cp(self):
        return self.w.checkpoint(self.project,'icp','Fixture segment decision','Choose fixture A or B.','test operator')

    def answer(self,c,decision='confirm'):
        return self.w.respond(self.project,c['id'],c['request_sha256'],'  Fixture choice A.\n','test owner',decision)

    def correction(self,**changes):
        r=self.w.load(self.project)['records']['icp']['output']
        args=dict(artifact=r['path'],source_sha256=r['sha256'],original='narrow segment',corrected='broader fictional segment',explanation='Fixture correction of recorded text only.',actor='test operator')
        args.update(changes)
        return self.w.correct(self.project,**args)

    def test_checkpoint_survives_resume_and_blocks_record(self):
        self.begun(); c=self.cp()
        resumed=Workbench(self.root).status(self.project)
        self.assertEqual(resumed['pending_checkpoint'],c)
        self.assertIn('Fixture segment decision',resumed['next_action'])
        self.assertEqual(resumed['readiness']['method'],'AWAITING_CONFIRMATION')
        with self.assertRaisesRegex(ValueError,'Awaiting'): self.record()
        self.answer(c); self.record()
        self.assertIsNone(self.w.status(self.project)['pending_checkpoint'])

    def test_checkpoint_response_exact_and_append_only(self):
        self.begun(); c=self.cp(); source=(self.w.folder(self.project)/c['path']).read_bytes()
        response=self.answer(c)
        self.assertEqual(response['response']['text'],'  Fixture choice A.\n')
        self.assertEqual(source,(self.w.folder(self.project)/c['path']).read_bytes())
        with self.assertRaisesRegex(ValueError,'mismatch'): self.answer(c)

    def test_wrong_identity_hash_and_parallel_request(self):
        self.begun(); c=self.cp()
        with self.assertRaises(ValueError):self.cp()
        for cid,h in [('cp-2',c['request_sha256']),('cp-1','0'*64)]:
            with self.assertRaises(ValueError):self.w.respond(self.project,cid,h,'fixture','test','confirm')
        self.assertIsNotNone(self.w.pending(self.w.load(self.project)))

    def test_response_cannot_approve_next_checkpoint(self):
        self.begun(); c=self.cp(); self.answer(c); nxt=self.cp()
        with self.assertRaises(ValueError):self.answer(c)
        self.assertEqual(self.w.status(self.project)['pending_checkpoint']['id'],nxt['id'])

    def test_nonconfirmation_cannot_release_work(self):
        for decision in ('revise','block'):
            with self.subTest(decision=decision):
                self.project=self.w.start('Define ICP.','Fictional fixture.',fictional=True)['project_id']
                self.begun()
                c=self.cp();self.answer(c,decision)
                with self.assertRaisesRegex(ValueError,'revision'):self.record()

    def test_checkpoint_needs_run_authority_and_started_step(self):
        self.add()
        with self.assertRaises(PermissionError):self.cp()
        self.grant()
        with self.assertRaises(ValueError):self.cp()

    def test_cross_project_checkpoint_isolation(self):
        self.begun(); c=self.cp()
        other=self.w.start('Define ICP.','Other fictional business.',fictional=True)['project_id']
        with self.assertRaises(ValueError):self.w.respond(other,c['id'],c['request_sha256'],'fixture','owner','confirm')

    def test_legacy_state_does_not_invent_progress(self):
        self.assertEqual(self.w.status(self.project)['checkpoint_tracking'],'NOT_RECORDED')
        self.assertIn('UNKNOWN',self.w.status(self.project)['readiness']['method'])

    def test_evidence_is_explicit_not_inferred_or_verified(self):
        self.w.update(self.project,'info',key='customer_proof',value='approved proof')
        self.assertEqual(self.w.status(self.project)['readiness']['evidence']['customer_proof']['status'],'UNKNOWN')
        self.w.evidence_status(self.project,'campaign_baseline','MISSING','Not supplied.','fixture')
        r=self.w.status(self.project)['readiness']
        self.assertEqual(r['evidence']['campaign_baseline']['status'],'MISSING')
        self.assertEqual(r['commercial'],'UNVERIFIED')
        with self.assertRaises(ValueError):self.w.evidence_status(self.project,'customer_proof','VERIFIED','claim','fixture')

    def test_ready_software_does_not_claim_evidence_ready(self):
        self.begun();r=self.w.status(self.project)
        self.assertTrue(r['authorization']['usable_for_new_application'])
        self.assertEqual(r['readiness']['evidence']['customer_proof']['status'],'UNKNOWN')

    def test_atomic_draft_uses_existing_discovery_and_rejects_authority(self):
        self.add();draft=self.w.design(self.w.load(self.project))
        other=self.w.start('Define ICP.','Fictional.',fictional=True)['project_id']
        self.w.prepare_workflow(other,draft)
        self.assertEqual(self.w.status(other)['status'],'AWAITING_AUTHORIZATION')
        with self.assertRaises(ValueError):self.w.prepare_workflow(other,draft)
        fresh=self.w.start('Define ICP.','Fictional.',fictional=True)['project_id']
        with self.assertRaises(ValueError):self.w.prepare_workflow(fresh,{**draft,'approved':True})
        bad=deepcopy(draft);bad['steps'][0]['skill']='email-deliverability-audit'
        with self.assertRaises(ValueError):self.w.prepare_workflow(fresh,bad)
        self.assertFalse(self.w.load(fresh)['steps'])

    def test_correction_preserves_original_and_report(self):
        self.begun();self.record();r=self.w.load(self.project)['records']['icp']['output']
        before=digest(self.w.folder(self.project)/r['path']);c=self.correction()
        self.assertEqual(before,digest(self.w.folder(self.project)/r['path']))
        self.assertIn(c['corrected'],self.w.report(self.project))
        self.assertEqual(self.w.validate(self.project)['status'],'PASS')
        with self.assertRaises(ValueError):self.correction()
        with self.assertRaisesRegex(ValueError,'downstream review'):self.w.synthesis(self.project)

    def test_correction_rejects_scope_paths_hashes_and_unrelated_excerpts(self):
        self.begun();self.record()
        for changes in [dict(artifact='../state.json'),dict(artifact='/tmp/other'),dict(source_sha256='0'*64),dict(original='not present'),dict(explanation=''),dict(corrected='narrow segment')]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):self.correction(**changes)
        self.assertFalse(self.w.load(self.project).get('corrections'))

    def test_correction_tampering_and_missing_file_fail_closed(self):
        self.begun();self.record();c=self.correction();p=self.w.folder(self.project)/c['path'];old=p.read_bytes()
        p.write_text('{}')
        with self.assertRaises(ValueError):self.w.status(self.project)
        p.write_bytes(old);p.unlink()
        with self.assertRaises(ValueError):self.w.status(self.project)

    def test_downstream_correction_blocks_begin_and_preserves_inputs(self):
        self.add();self.add('persona','persona-definer',['icp']);self.grant()
        self.w.begin(self.project,'icp');self.record();self.w.begin(self.project,'persona')
        old=self.w.load(self.project)['started']['persona']['input'];before=digest(self.w.folder(self.project)/old)
        c=self.correction();self.assertEqual(c['downstream_review'],['persona'])
        with self.assertRaisesRegex(ValueError,'downstream review'):self.w.begin(self.project,'persona')
        self.assertEqual(before,digest(self.w.folder(self.project)/old))

    def test_correction_after_final_keeps_sealed_run_and_old_export_valid(self):
        self.begun();self.record();self.w.finalize(self.project)
        old=self.w.load(self.project)['export_directory'];self.correction()
        self.assertEqual(self.w.validate(self.project)['status'],'PASS')
        new=self.w.export(self.project)
        self.assertNotEqual(str(self.w.folder(self.project)/old),new)
        self.assertIn('broader fictional segment',(Path(new)/'summary.md').read_text())

    def test_expired_and_archived_authorization_explanation(self):
        self.add();self.grant();data=json.loads(self.policy.read_text())
        for status in ('EXPIRED','ARCHIVED','REVOKED'):
            grant=data['grants'][0];grant['state']='active' if status=='EXPIRED' else status.lower()
            if status=='EXPIRED':grant['expires_at']='2000-01-01T00:00:00+00:00'
            if status=='ARCHIVED':grant['capabilities']=['historical_validation']
            self.policy.write_text(json.dumps(data));r=self.w.status(self.project)
            self.assertEqual(r['authorization']['state'],status)
            self.assertFalse(r['authorization']['usable_for_new_application'])
            with self.assertRaises(PermissionError):self.w.begin(self.project,'icp')

    def test_overview_is_read_only_and_authorization_packet_has_no_grant(self):
        self.add();before=self.w.load(self.project)['revision'];r=self.w.overview(self.project)
        self.assertEqual(before,self.w.load(self.project)['revision']);self.assertIn('recommendations',r)
        packet=self.w.approval_request(self.project)
        self.assertEqual(packet['kind'],'approval_request_not_authority');self.assertIn('beginner_checklist',packet)
        with self.assertRaises(PermissionError):self.w.authorize(self.project,'approved')

    def test_three_original_copy_confirmations_are_ordered_and_required(self):
        self.w.update(self.project,'clarify',objective='Write cold email copy.')
        self.add('copy','campaign-copywriting')
        # Temporary reviewed policy fixtures only, never actual permission.
        source=json.loads((ROOT/'validation/phase-7-5-hands-on/instruction-reviews.json').read_text())
        target=self.root/'experiments/phase-5-multi-skill/validation/instruction-reviews.json'
        target.parent.mkdir(parents=True);target.write_text(json.dumps(source))
        with patch.object(fixtures,'ROOT',self.root):self.grant()
        self.w.begin(self.project,'copy');self.output('copy','Fixture text.')
        for index,label in enumerate(['Campaign direction','Subject line and opening sentence','Body structure']):
            with self.assertRaisesRegex(ValueError,'confirmations'):
                self.w.record(self.project,'copy',evaluation='Fixture',methods=[{'requirement':'fixture','output_excerpt':'Fixture text.'}])
            c=self.w.checkpoint(self.project,'copy','Operator label cannot skip gate','Choose fictional option A.','test')
            self.assertIn(label,c['label']);self.answer(c)
        self.w.record(self.project,'copy',evaluation='Fixture',methods=[{'requirement':'fixture','output_excerpt':'Fixture text.'}])

    def test_readiness_annotations_never_change_grant_binding(self):
        self.begun();state=self.w.load(self.project);before=self.w.design(state)
        self.w.evidence_status(self.project,'customer_proof','SUPPLIED_UNVERIFIED','Operator assertion only.','fixture')
        self.assertEqual(before,self.w.design(self.w.load(self.project)))
        self.assertTrue(self.w.status(self.project)['authorization']['usable_for_new_application'])

    def test_draft_cycle_fails_without_publishing_revision(self):
        self.add();draft=self.w.design(self.w.load(self.project));draft['steps'][0]['depends_on']=['icp']
        other=self.w.start('Define ICP.','Fictional.',fictional=True)['project_id'];before=self.w.load(other)['revision']
        with self.assertRaises(ValueError):self.w.prepare_workflow(other,draft)
        self.assertEqual(before,self.w.load(other)['revision'])

    def test_checkpoint_requests_and_responses_detect_tampering(self):
        self.begun();c=self.cp();response=self.answer(c)
        for ref in (c['path'],response['response_path']):
            p=self.w.folder(self.project)/ref;old=p.read_bytes();p.write_text('{}')
            with self.assertRaises(ValueError):self.w.status(self.project)
            p.write_bytes(old)

    def test_correction_never_changes_design_or_permission_and_cross_project_path_denied(self):
        self.begun();self.record();before=self.w.design(self.w.load(self.project));self.correction()
        self.assertEqual(before,self.w.design(self.w.load(self.project)))
        with self.assertRaises(ValueError):self.correction(artifact='../p-other/revisions/000001/output.md')



class FrozenDiscoveryTests(unittest.TestCase):
    def test_frozen_new_cases_results_and_honest_known_misses(self):
        import importlib.util
        p=ROOT/'validation/phase-7-6-usability/evaluate_discovery.py'
        spec=importlib.util.spec_from_file_location('evaluate76',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        r=m.evaluate()
        self.assertGreaterEqual(r['cases'],40)
        self.assertGreaterEqual(r['top_one'],40)
        self.assertEqual(r['irrelevant_recommendations'],0)
        self.assertTrue(all(row['companions'] for row in r['results']))

    def test_legacy_replay_remains_distinct_from_new_discovery(self):
        query='Write cold email copy.'
        old=Hub(discovery_version=1).discover(query);new=Hub().discover(query)
        self.assertNotIn('spam-word-checker',[r['slug'] for r in old['results']])
        self.assertIn('spam-word-checker',[r['slug'] for r in new['results']])
