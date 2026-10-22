"""Fictional-only adapter tests; approval-positive fixtures never touch the real allowlist."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from hub.engine import Hub, ROOT
from hub.pilot import ADAPTER_ID, adapter_hash, execute_approved, execution_readiness, independent_icp, pilot, validate_input


class DemonstrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = Hub()
        cls.inputs = json.loads((ROOT / 'examples/harborops-icp-pilot.json').read_text())

    def test_pilot_is_independent_and_legacy_adapter_is_blocked(self):
        result = pilot(self.hub)
        self.assertEqual(result['status'], 'demonstration_complete')
        self.assertEqual(result['mode'], 'independent_fictional_demonstration')
        self.assertFalse(result['original_skill_executed'])
        self.assertFalse(result['imported_skill_activated'])
        self.assertFalse(result['external_actions'])
        self.assertEqual(result['original_skill_review']['status'], 'blocked')
        self.assertEqual(result['test_outcome'], 'passed')
        self.assertEqual(result['shortlist_ids'], ['growing-b2b-software', 'logistics-software'])
        self.assertEqual([h['coverage_points'] for h in result['hypotheses']], [8, 5, 3])

    def test_missing_inputs_are_helpful(self):
        result = pilot(self.hub, data={'fictional': True, 'company': 'HarborOps'})
        self.assertEqual(result['status'], 'needs_input')
        self.assertIn('buyer_roles', result['missing_inputs'])
        self.assertIn('segments', result['missing_inputs'])
        self.assertEqual(result['hypotheses'], [])

    def test_malformed_inputs_rejected(self):
        variants = []
        for field, value in [('fictional', False), ('company', ''), ('buyer_roles', []),
                             ('segments', []), ('target_countries', ['USA']),
                             ('employee_range', {'min': True, 'max': 1000}),
                             ('monthly_budget_usd', {'min': 5000, 'max': 1000})]:
            data = deepcopy(self.inputs); data[field] = value; variants.append(data)
        data = deepcopy(self.inputs);data['segments'][0]['buyer_role_ids']=['unknown-role'];variants.append(data)
        data = deepcopy(self.inputs);data['segments'][1]['id']=data['segments'][0]['id'];variants.append(data)
        data = deepcopy(self.inputs);data['command']='not permitted';variants.append(data)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(ValueError):
                independent_icp(data)

    def test_outputs_change_with_inputs_not_a_fixed_answer(self):
        data = deepcopy(self.inputs)
        data['product_capabilities'] = ['owner assignment']
        result = independent_icp(data)
        self.assertEqual(result['hypotheses'][0]['coverage_points'], 6)
        self.assertEqual(result['test_outcome'], 'needs_review')
        self.assertTrue(any(h['uncovered_needs'] for h in result['hypotheses']))

    def test_filters_exclude_ineligible_geography_and_size(self):
        data = deepcopy(self.inputs)
        data['segments'][0]['country'] = 'Canada'  # malformed code must first be rejected
        with self.assertRaises(ValueError):
            validate_input(data)
        data['segments'][0]['country'] = 'CA'
        data['segments'][1]['employees'] = {'min': 5, 'max': 50}
        result = independent_icp(data)
        self.assertEqual(result['shortlist_ids'], ['multi-team-services'])
        self.assertEqual(sum(h['eligibility']=='exclude_by_supplied_filters' for h in result['hypotheses']),2)
        self.assertEqual(result['test_outcome'], 'needs_review')

    def test_instruction_use_does_not_authorize_legacy_code_adapter(self):
        for slug in ('icp-definer', 'offer-definer', 'the-clay-expert'):
            with self.subTest(slug=slug), self.assertRaises(PermissionError):
                execute_approved(self.hub, slug, self.inputs)
        with self.assertRaises(ValueError):
            execute_approved(self.hub, "__import__('os').system('echo forbidden')", self.inputs)

    def test_no_shell_or_network_dispatch(self):
        data = deepcopy(self.inputs)
        data['company'] = 'HarborOps $(echo fictional)'
        with patch('subprocess.run', side_effect=AssertionError('No process dispatch allowed')), patch('os.system', side_effect=AssertionError('No shell allowed')), patch('urllib.request.urlopen', side_effect=AssertionError('No network allowed')):
            result = pilot(self.hub, data=data)
        self.assertEqual(result['company'], data['company'])

    def test_readonly_catalog_and_originals(self):
        paths = list((ROOT / 'catalog').glob('*')) + list((ROOT / 'skills-library').rglob('SKILL.md')) + [ROOT / 'hub/execution-approvals.json']
        before = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()}
        pilot(self.hub)
        self.assertEqual(before,{p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in before})
        from hub.native_icp import NATIVE_PATH, native_skill_errors
        self.assertEqual(list((ROOT / '.agents/skills').rglob('SKILL.md')), [ROOT / NATIVE_PATH])
        self.assertFalse(native_skill_errors(ROOT))

    def test_outbound_quality_steps_are_distinct(self):
        plan = self.hub.plan('Plan an outbound campaign')
        quality = next(s for s in plan['steps'] if s['stage']=='quality')
        self.assertEqual([s['id'] for s in quality['preparation_steps']], ['icp_fit','contact_data_quality','email_verification'])
        ids = [p['id'] for s in plan['steps'] for p in s.get('preparation_steps', [])]
        self.assertIn('campaign_copy_review', ids)
        self.assertIn('human_external_action_approval', ids)
        self.assertIn('Unsupported', plan['operation_states']['sending'])
        self.assertEqual(len(plan['steps']),9)


class ApprovalGateTests(unittest.TestCase):
    def setUp(self):
        actual = Hub()
        self.inputs = json.loads((ROOT / 'examples/harborops-icp-pilot.json').read_text())
        self.row = deepcopy(actual.by_slug['icp-definer'])
        self.pointer = deepcopy(actual.by_slug['the-clay-expert'])
        self.temp = tempfile.TemporaryDirectory(prefix='fictional-approval-test-')
        self.root = Path(self.temp.name)
        for row in (self.row,self.pointer):
            path = self.root / row['path'];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((ROOT/row['path']).read_bytes())
        (self.root/'hub').mkdir()
        self.hub = SimpleNamespace(root=self.root,by_id={r['id']:r for r in (self.row,self.pointer)},by_slug={'icp-definer':self.row,'the-clay-expert':self.pointer})
        self.approval = {'skill_id':self.row['id'],'skill_sha256':self.row['content_hash']['value'],
                         'adapter_id':ADAPTER_ID,'adapter_sha256':adapter_hash(),'scope':'fictional_local_only',
                         'decision':'approved','human_approval_evidence':'Fictional test fixture only; no approval of any real repository skill.'}
        self.review = {'skill_sha256':self.row['content_hash']['value'],'status':'ready_for_adapter_review',
                       'source_provenance':'verified','license_and_usage_rights':'verified','dependencies':'reviewed',
                       'codex_compatibility':'adapter_reviewed','security_review':'reviewed','adapter_test':'passed','missing_resources':[]}
        self.save()

    def tearDown(self):
        self.temp.cleanup()

    def save(self):
        (self.root/'hub/execution-approvals.json').write_text(json.dumps({'schema_version':1,'approvals':[self.approval]}))
        (self.root/'hub/pilot-readiness.json').write_text(json.dumps({'schema_version':1,'reviews':{self.row['id']:self.review}}))

    def test_positive_hypothetical_adapter_execution_in_fixture_only(self):
        result = execute_approved(self.hub,'icp-definer',self.inputs)
        self.assertEqual(result['mode'],'approved_local_adapter_demonstration')
        self.assertEqual(result['test_outcome'],'passed')
        self.assertFalse(result['original_skill_executed'])

    def test_changed_skill_bytes_invalidate_approval_even_after_loading(self):
        path=self.root/self.row['path'];path.write_bytes(path.read_bytes()+b'\nFictional test change')
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)

    def test_stale_skill_hash_rejected(self):
        self.approval['skill_sha256']='0'*64;self.save()
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)

    def test_stale_or_arbitrary_adapter_rejected(self):
        for key,value in [('adapter_id','os.system'),('adapter_sha256','0'*64)]:
            old=self.approval[key];self.approval[key]=value;self.save()
            with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)
            self.approval[key]=old

    def test_reference_pointer_and_other_bindings_cannot_bypass(self):
        self.approval['skill_id']=self.pointer['id'];self.approval['skill_sha256']=self.pointer['content_hash']['value'];self.save()
        with self.assertRaises(PermissionError):execute_approved(self.hub,'the-clay-expert',self.inputs)

    def test_readiness_missing_resources_and_unknown_rights_block(self):
        for key,value in [('missing_resources',['absent-helper.py']),('license_and_usage_rights','needs_review'),('source_provenance','unknown')]:
            old=self.review[key];self.review[key]=value;self.save()
            with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)
            self.review[key]=old

    def test_phase3_packet_and_empty_approvals_do_not_authorize(self):
        self.approval={'skill_id':self.row['id'],'content_hash':self.row['content_hash']['value'],'gates':{}}
        self.save()
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)
        (self.root/'hub/execution-approvals.json').write_text(json.dumps({'schema_version':1,'approvals':[]}))
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)

    def test_broader_scope_and_consequential_actions_rejected(self):
        self.approval['scope']='send-email';self.save()
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs,consequential_actions=['send'])

    def test_missing_approval_evidence_and_duplicate_approvals_rejected(self):
        self.approval['human_approval_evidence']='';self.save()
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)
        (self.root/'hub/execution-approvals.json').write_text(json.dumps({'schema_version':1,'approvals':[self.approval,self.approval]}))
        with self.assertRaises(PermissionError):execute_approved(self.hub,'icp-definer',self.inputs)


class PilotCommandTests(unittest.TestCase):
    def test_pilot_and_blocked_execution_cli(self):
        command=[sys.executable,'-B',str(ROOT/'scripts/hub.py')]
        result=subprocess.run(command+['pilot','icp-definer','--json'],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)['original_skill_review']['status'],'blocked')
        blocked=subprocess.run(command+['execute-approved','icp-definer'],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(blocked.returncode,2)
        self.assertIn('Execution blocked',blocked.stderr)


if __name__=='__main__':unittest.main()
