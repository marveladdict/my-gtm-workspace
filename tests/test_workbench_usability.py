"""Phase 7.6 software fixtures only: no actual imported-method application.

Temporary grants and owner response strings test enforcement; they are not
owner decisions for HarborMint or any real run. No tools/accounts are invoked.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from hub.engine import Hub, ROOT
from hub.multi_skill import check_run, digest
from hub.skill_use import document_hash
from hub.workbench import Workbench, encoded
from hub.workbench_guidance import COPY_CHECKPOINTS


class UsabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        for area in ('skills-library','catalog','.agents','hub'):
            shutil.copytree(ROOT/area,self.root/area)
        self.w=Workbench(self.root)
        self.p=self.w.start('Define an ICP and buyer personas, then write email copy.',
                            'Fictional software fixture, no real customer data.',fictional=True)['project_id']

    def spec(self,step,skill,after=None):
        return {'id':step,'skill':skill,'reason':'Software fixture selection only.',
                'depends_on':after or [],'requires':['business'],'expects':'Tiny software fixture text.',
                'handoff_contract':'Carry the fixture text, not a GTM claim.'}

    def design(self,copy=False,two=False):
        specs=[self.spec('copy','campaign-copywriting')] if copy else [self.spec('icp','icp-definer')]
        if two:specs.append(self.spec('persona','persona-definer',['icp']))
        return {'schema_version':1,'kind':'workflow_draft_not_authority','steps':specs,
                'queries':[],'evidence':{'customer_proof':{'status':'MISSING','note':'Fixture explicitly has no proof.'}}}

    def grant(self):
        state=self.w.load(self.p);plan=self.w.plan(self.p,state);reviews=[]
        for s in plan['steps']:
            reviews.append({'skill_id':s['skill_id'],'path':s['path'],'source_sha256':s['source_sha256'],
                'complete_source_read':True,'decision':{'decision':'approved','full_text_review':True,
                'compatibility':'direct_markdown','safety':'reviewed_text_only','scope':'fictional_text_only',
                'rights':'no_express_private_use_restriction_identified','authorization':'TEMPORARY SOFTWARE FIXTURE ONLY; no genuine owner permission or method execution.',
                'reviewer':'software fixture','reviewed_on':'2026-10-27','review_document':'fixture-reviews.json'}})
        path=self.root/'fixture-reviews.json';path.write_bytes(encoded(reviews))
        grant={'authorization_id':'unit-only','run_id':self.p,'state':'active',
            'capabilities':['instruction_application','historical_validation'],'scope':'fictional_text_only',
            'expires_at':(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),
            'run_directory':str((self.w.folder(self.p)/'run').relative_to(self.root)),
            'objective_sha256':document_hash(state['objective']),'brief_sha256':document_hash(state['brief']),
            'design_sha256':document_hash(self.w.design(state)),
            'review_evidence':{'path':'fixture-reviews.json','sha256':digest(path)},
            'skills':[{k:r[k] for k in ('skill_id','path','source_sha256')}|{'review_sha256':document_hash(r)} for r in reviews]}
        (self.root/'hub/workflow-authorizations.json').write_bytes(encoded({'schema_version':1,'grants':[grant]}))
        self.w.authorize(self.p,'unit-only')
        return grant

    def record(self,step,body='Fixture length: 80 characters.',uses=None,acks=None):
        folder=self.w.folder(self.p);(folder/f'inbox/{step}/output.md').write_text(body)
        return self.w.record(self.p,step,evaluation='Software fixture, no GTM quality claim.',
            methods=[{'requirement':'fixture','output_excerpt':body}],uses=uses or {},ack_corrections=acks)

    def copy_ready(self):
        self.w.setup(self.p,self.design(copy=True));self.grant();self.w.begin(self.p,'copy')

    def ask(self,gate):
        return self.w.checkpoint(self.p,step='copy',checkpoint=gate,request='Fixture question '+gate,by='fixture operator')

    def answer(self,gate,decision='approved',evidence=None):
        state=self.w.load(self.p);entry=next(e for e in reversed(state['checkpoint_log']) if e['checkpoint']==gate)
        return self.w.answer(self.p,step='copy',checkpoint=gate,request_hash=entry['request']['sha256'],
            response='Fixture literal response, not an owner instruction.',decision=decision,by='fixture owner',evidence_id=evidence or 'fixture-response-'+gate)

    def recorded_icp(self,two=False):
        self.w.setup(self.p,self.design(two=two));self.grant();self.w.begin(self.p,'icp');self.record('icp')

    def correction(self,**changes):
        ref=self.w.load(self.p)['records']['icp']['output']
        values=dict(correction_id='length-note',step='icp',artifact=ref['path'],expected_hash=ref['sha256'],
                    original='Fixture length: 80 characters.',corrected='Fixture length: 82 characters.',
                    reason='Fixture annotation preserves a counting error.',by='fixture reviewer',kind='annotation')
        values.update(changes)
        return self.w.correct(self.p,**values)

    def test_guided_setup_saves_one_revision_and_real_discovery(self):
        before=self.w.load(self.p)['revision'];r=self.w.setup(self.p,self.design(two=True))
        self.assertEqual(r['revision'],before+1);self.assertEqual(len(r['plan']['steps']),2)
        self.assertEqual(r['status'],'AWAITING_AUTHORIZATION')
        self.assertTrue(r['recommendations']['results']);self.assertIsNone(self.w.load(self.p)['authorization_id'])

    def test_forged_draft_fields_are_rejected_without_mutation(self):
        for key in ['approved','authorization_id','files','records','grant']:
            before=(self.w.folder(self.p)/'CURRENT').read_bytes();d=self.design();d[key]=True
            with self.subTest(key=key),self.assertRaises(ValueError):self.w.setup(self.p,d)
            self.assertEqual((self.w.folder(self.p)/'CURRENT').read_bytes(),before)

    def test_invalid_graph_setup_is_atomic(self):
        d=self.design(two=True);d['steps'][0]['depends_on']=['persona'];before=self.w.load(self.p)['revision']
        with self.assertRaises(ValueError):self.w.setup(self.p,d)
        self.assertEqual(self.w.load(self.p)['revision'],before)

    def test_unrelated_selection_cannot_bypass_discovery(self):
        d=self.design();d['steps'][0]['skill']='ms-email-waterfall'
        with self.assertRaises(ValueError):self.w.setup(self.p,d)

    def test_copy_original_gate_definitions_are_bound_to_design(self):
        self.w.setup(self.p,self.design(copy=True));s=self.w.load(self.p)
        self.assertEqual(s['steps'][0]['checkpoints'],COPY_CHECKPOINTS)
        d=self.design(copy=True);d['steps'][0]['checkpoints']=[]
        with self.assertRaises(ValueError):self.w.setup(self.p,d)

    def test_software_readiness_never_means_evidence_or_commercial_proof(self):
        self.w.setup(self.p,self.design());self.grant();r=self.w.status(self.p)
        self.assertTrue(r['software_readiness']['authorized_operations_available'])
        self.assertEqual(r['evidence_readiness']['customer_proof']['status'],'MISSING')
        self.assertEqual(r['commercial_readiness'],'UNVERIFIED')
        self.assertEqual(r['evidence_readiness']['campaign_baseline']['status'],'UNKNOWN')

    def test_generic_business_text_does_not_infer_evidence(self):
        self.w.update(self.p,'info',key='business',value='Our customers have verified amazing commercial results.')
        self.assertEqual(self.w.status(self.p)['evidence_readiness']['customer_proof']['status'],'UNKNOWN')

    def test_checkpoint_needs_current_run_authority_and_begin(self):
        self.w.setup(self.p,self.design(copy=True))
        with self.assertRaises(PermissionError):self.ask('direction')
        self.grant()
        with self.assertRaises(ValueError):self.ask('direction')

    def test_pending_checkpoint_visible_in_fresh_process_and_resume(self):
        self.copy_ready();self.ask('direction');fresh=Workbench(self.root).status(self.p)
        self.assertIn('Awaiting your confirmation',fresh['next_action'])
        self.assertEqual(fresh['method_readiness']['state'],'WAITING_FOR_CONFIRMATION')
        self.assertEqual(fresh['method_readiness']['checkpoints'][0]['label'],'Campaign direction')

    def test_checkpoint_identity_and_order(self):
        self.copy_ready()
        with self.assertRaises(ValueError):self.ask('body')
        self.ask('direction')
        with self.assertRaises(ValueError):self.ask('direction')
        with self.assertRaises(ValueError):self.ask('subject-opening')

    def test_wrong_hash_or_other_checkpoint_response_rejected(self):
        self.copy_ready();self.ask('direction')
        for gate,h in [('direction','0'*64),('body',self.w.load(self.p)['checkpoint_log'][0]['request']['sha256'])]:
            with self.subTest(gate=gate),self.assertRaises(ValueError):
                self.w.answer(self.p,step='copy',checkpoint=gate,request_hash=h,response='fixture',decision='approved',by='fixture',evidence_id='fixture-message')

    def test_exact_owner_response_preserved_and_not_reused(self):
        self.copy_ready();self.ask('direction');self.answer('direction',evidence='fixture-one')
        entry=self.w.load(self.p)['checkpoint_log'][0];response=json.loads((self.w.folder(self.p)/entry['response']['path']).read_text())
        self.assertEqual(response['response'],'Fixture literal response, not an owner instruction.')
        self.ask('subject-opening')
        with self.assertRaises(ValueError):self.answer('subject-opening',evidence='fixture-one')
        with self.assertRaises(ValueError):self.answer('direction')

    def test_record_blocked_until_all_three_gates(self):
        self.copy_ready()
        for gate in ['direction','subject-opening','body']:
            with self.assertRaises(ValueError):self.record('copy')
            self.ask(gate);self.answer(gate)
        self.assertEqual(self.record('copy')['completed_steps'],1)

    def test_rejected_question_retry_is_append_only(self):
        self.copy_ready();self.ask('direction');self.answer('direction',decision='rejected')
        old=self.w.load(self.p)['checkpoint_log'][0];path=self.w.folder(self.p)/old['request']['path'];before=path.read_bytes()
        with self.assertRaises(ValueError):self.ask('direction')
        self.w.checkpoint(self.p,step='copy',checkpoint='direction',request='Revised fixture question',by='fixture',retry=True)
        self.assertEqual(path.read_bytes(),before);self.assertEqual(len(self.w.load(self.p)['checkpoint_log']),2)

    def test_missing_or_corrupt_confirmation_artifact_fails_closed(self):
        self.copy_ready();self.ask('direction');e=self.w.load(self.p)['checkpoint_log'][0]
        path=self.w.folder(self.p)/e['request']['path'];original=path.read_bytes();path.write_text('tampered')
        with self.assertRaises(ValueError):self.w.status(self.p)
        path.write_bytes(original);path.unlink()
        with self.assertRaises(ValueError):self.w.status(self.p)

    def test_decision_label_without_response_artifact_cannot_approve_a_gate(self):
        self.copy_ready();self.ask('direction');state=self.w.load(self.p)
        state['checkpoint_log'][0]['decision']='approved'
        with self.w.locked(self.w.folder(self.p)):
            self.w.commit(self.w.folder(self.p),state,'deliberate_fixture_corruption')
        with self.assertRaises(ValueError):self.w.load(self.p)

    def test_expired_and_archived_grants_cannot_record_confirmations(self):
        self.copy_ready();self.ask('direction');path=self.root/'hub/workflow-authorizations.json';data=json.loads(path.read_text())
        for mode in ['expired','archived']:
            value=deepcopy(data)
            if mode=='expired':value['grants'][0]['expires_at']=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
            else:value['grants'][0].update(state='archived',capabilities=['historical_validation'])
            path.write_bytes(encoded(value))
            with self.subTest(mode=mode),self.assertRaises(PermissionError):self.answer('direction')
            self.assertIn(self.w.authorization(self.p)['state'],{'EXPIRED','ARCHIVED'})

    def test_cross_project_confirmation_cannot_use_other_request(self):
        self.copy_ready();self.ask('direction');first=self.w.load(self.p)['checkpoint_log'][0]['request']['sha256']
        other=self.w.start('Write a fictional cold email.','Fixture only.',fictional=True)['project_id']
        with self.assertRaises((ValueError,PermissionError)):
            self.w.answer(other,step='copy',checkpoint='direction',request_hash=first,response='fixture',decision='approved',by='fixture',evidence_id='cross-project')

    def test_authorization_guidance_lists_sources_expiry_exclusions_and_checklist(self):
        self.w.setup(self.p,self.design(copy=True));r=self.w.authorization(self.p)
        self.assertEqual(r['state'],'NOT_REGISTERED');self.assertTrue(r['skills'][0]['source_sha256'])
        self.assertEqual(len(r['separate_confirmations'][0]['checkpoints']),3);self.assertTrue(r['review_checklist'])
        self.grant();r=self.w.authorization(self.p);self.assertEqual(r['state'],'ACTIVE');self.assertTrue(r['expires_at'])

    def test_correction_preserves_original_and_is_attributable(self):
        self.recorded_icp();ref=self.w.load(self.p)['records']['icp']['output'];path=self.w.folder(self.p)/ref['path'];old=path.read_bytes()
        r=self.correction();self.assertEqual(path.read_bytes(),old);c=r['corrections'][0]
        self.assertEqual(c['by'],'fixture reviewer');self.assertEqual(c['original_sha256'],ref['sha256'])
        self.assertIn('82 characters',self.w.report(self.p))

    def test_duplicate_corrections_rejected(self):
        self.recorded_icp();self.correction()
        with self.assertRaises(ValueError):self.correction()
        with self.assertRaises(ValueError):self.correction(correction_id='another-id')

    def test_correction_wrong_hash_path_scope_or_anchor_rejected(self):
        self.recorded_icp()
        for change in [dict(expected_hash='0'*64),dict(artifact='../other/output.md'),dict(original='unrelated absent excerpt'),dict(kind='scope'),dict(reason='')]:
            with self.subTest(change=change),self.assertRaises(ValueError):self.correction(**change)

    def test_correction_cannot_amend_input_design_or_owner_response(self):
        self.recorded_icp();state=self.w.load(self.p);ref=state['records']['icp']['input']
        with self.assertRaises(ValueError):self.correction(artifact=ref['path'],expected_hash=ref['sha256'])
        with self.assertRaises(ValueError):self.correction(step='not-a-record')

    def test_correction_tamper_and_ref_hash_mismatch_are_rejected(self):
        self.recorded_icp();self.correction();ref=self.w.load(self.p)['corrections'][0];path=self.w.folder(self.p)/ref['path'];path.write_text('{}')
        with self.assertRaises(ValueError):self.w.load(self.p)

    def test_wrong_correction_reference_hash_is_rejected(self):
        self.recorded_icp();self.correction();state=self.w.load(self.p)
        state['corrections'][0]['sha256']='0'*64
        with self.w.locked(self.w.folder(self.p)):
            self.w.commit(self.w.folder(self.p),state,'deliberate_fixture_corruption')
        with self.assertRaises(ValueError):self.w.load(self.p)

    def test_assumption_change_flags_and_blocks_frozen_downstream(self):
        self.recorded_icp(two=True);started=self.w.begin(self.p,'persona');path=self.w.folder(self.p)/started['input'];before=path.read_bytes()
        r=self.correction(kind='assumption');self.assertEqual(r['corrections'][0]['affected_started_steps'],['persona'])
        self.assertTrue(r['corrections'][0]['reauthorization_required'])
        with self.assertRaises(ValueError):self.w.begin(self.p,'persona')
        with self.assertRaises(ValueError):self.record('persona',uses={'icp':'fixture'})
        self.assertEqual(path.read_bytes(),before)

    def test_downstream_annotation_requires_explicit_record_ack(self):
        self.recorded_icp(two=True);self.correction();started=self.w.begin(self.p,'persona')
        inputs=json.loads((self.w.folder(self.p)/started['input']).read_text());self.assertEqual(inputs['corrections'][0]['id'],'length-note')
        with self.assertRaises(ValueError):self.record('persona',uses={'icp':'Fixture'})
        self.assertEqual(self.record('persona',uses={'icp':'Fixture'},acks=['length-note'])['completed_steps'],2)

    def test_post_final_correction_does_not_rewrite_sealed_run_or_export(self):
        self.recorded_icp();self.w.finalize(self.p);state=self.w.load(self.p);folder=self.w.folder(self.p)
        run_hash=digest(folder/'run/run.json');old_export=folder/state['export_directory'];strategy_hash=digest(old_export/'strategy.md')
        self.correction();self.assertEqual(self.w.validate(self.p)['status'],'PASS');self.w.export(self.p)
        self.assertEqual(digest(folder/'run/run.json'),run_hash);self.assertEqual(digest(old_export/'strategy.md'),strategy_hash)
        new=self.w.load(self.p);self.assertIn('length-note',(folder/new['export_directory']/'summary.md').read_text())

    def test_synthesis_requires_current_correction_snapshot_and_literal_notice(self):
        self.recorded_icp();self.w.synthesis(self.p);self.correction();folder=self.w.folder(self.p)
        (folder/'inbox/final/strategy.md').write_text('Fixture')
        with self.assertRaises(ValueError):self.w.finalize(self.p,synthesis=True,uses={'icp':'Fixture'})
        self.w.synthesis(self.p)
        with self.assertRaises(ValueError):self.w.finalize(self.p,synthesis=True,uses={'icp':'Fixture'})
        (folder/'inbox/final/strategy.md').write_text('Fixture length-note: Fixture length: 82 characters.')
        self.assertEqual(self.w.finalize(self.p,synthesis=True,uses={'icp':'Fixture'})['status'],'COMPLETED')

    def test_sealed_run_cannot_drop_mandatory_confirmation_evidence(self):
        self.copy_ready()
        for gate in ['direction','subject-opening','body']:self.ask(gate);self.answer(gate)
        self.record('copy');self.w.finalize(self.p);folder=self.w.folder(self.p);state=self.w.load(self.p)
        ref=state['record_refs']['copy'];p=folder/'run'/ref;r=json.loads(p.read_text());r['checkpoints']=[];p.write_bytes(encoded(r))
        with self.assertRaises(ValueError):check_run(self.w.hub,folder/'run',minimum=1)

    def test_legacy_project_is_read_only_with_unknown_checkpoint_metadata(self):
        legacy='p-6ce38cfb7e0e41228a4e7b4086bfac6c';source=ROOT/'workbench/projects'/legacy;target=self.root/'workbench/projects'/legacy
        review_path=Path('validation/phase-7-5-hands-on/instruction-reviews.json')
        (self.root/review_path).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/review_path,self.root/review_path)
        shutil.copytree(source,target);before=(target/'CURRENT').read_bytes();r=self.w.overview(legacy)
        self.assertEqual(r['method_readiness']['checkpoint_metadata'],'UNKNOWN_NOT_RECORDED')
        self.assertEqual((target/'CURRENT').read_bytes(),before);self.assertEqual(self.w.validate(legacy)['status'],'PASS')

    def test_overview_and_setup_never_dispatch_external_operations(self):
        with patch('subprocess.run',side_effect=AssertionError('No subprocess may be dispatched here')):
            r=self.w.setup(self.p,self.design());self.assertFalse(r['recommendations']['safety']['external_actions'])


class Discovery76Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.hub=Hub()

    def test_frozen_new_cases_keep_expected_primaries_companions_and_clarifications(self):
        base=ROOT/'validation/phase-7-6-usability';raw=(base/'discovery-cases.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),json.loads((base/'discovery-freeze.json').read_text())['sha256'])
        for c in json.loads(raw)['cases']:
            with self.subTest(case=c['id']):
                r=self.hub.discover(c['request']);names=[v['slug'] for v in r['results']]
                if c['primary']:
                    self.assertEqual(names[0],c['primary']);self.assertTrue(set(c['required_complements'])<=set(names))
                else:
                    self.assertEqual(names,[]);self.assertEqual(r['status']=='clarification_needed',c['expected']=='clarify')

    def test_legacy_discovery_replay_is_explicit_and_unchanged(self):
        q='Check my cold email for spam words.'
        self.assertNotEqual(self.hub.discover(q,discovery_version=1)['results'][0]['slug'],'spam-word-checker')
        self.assertEqual(self.hub.discover(q)['results'][0]['slug'],'spam-word-checker')

    def test_discovery_is_not_permission(self):
        r=self.hub.discover('Write cold email copy.')
        self.assertFalse(r['safety']['imported_skills_executed']);self.assertFalse(r['safety']['external_actions'])
        self.assertIn('Required copy-screening companion',' '.join(why for row in r['results'] for why in row['why']))
