import hashlib,json,shutil,tempfile,unittest
from pathlib import Path
from hub.engine import Hub,ROOT,markdown
from hub.multi_skill import prepare
from hub.history import validate

BASE=ROOT/'validation/phase-6-1'
class ContradictionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.hub=Hub()
 def test_frozen_conflicts_and_controls(self):
  for case in json.loads((BASE/'fixtures/conflicts.json').read_text()):
   with self.subTest(case=case['id']):
    r=self.hub.discover(case['request']);self.assertEqual(r['status']=='clarification_needed',case['should_clarify'])
    if case['should_clarify']:
     self.assertEqual(r['results'],[]);self.assertTrue(r['interpretation']['conflicts']);self.assertIn('Clarification',markdown(r))
 def test_original_five_conflicts(self):
  for case in json.loads((BASE/'fixtures/original-conflicts.json').read_text()):
   r=self.hub.discover(case['request']);self.assertEqual(r['status'],'clarification_needed');self.assertEqual(r['results'],[])
 def test_no_planning_bypass_through_queries_or_design(self):
  bad='Write email copy but do not draft any email text.'
  self.assertEqual(self.hub.plan(bad)['status'],'clarification_needed')
  r=prepare(self.hub,'Define buyer personas.',{'fictional':True},{'queries':[bad],'steps':[{'id':'x','skill':'persona-definer','depends_on':[],'reason':'test'}]})
  self.assertEqual(r['status'],'clarification_needed');self.assertEqual(r['steps'],[])
 def test_segmentation_alias_does_not_mean_contact_segmentation(self):
  self.assertEqual(self.hub.discover('Group potential companies into account segments.')['results'][0]['slug'],'icp-definer')
  self.assertNotEqual(self.hub.discover('Segment a poem into verses.')['status'],'matched')
 def test_frozen_paraphrases(self):
  for case in json.loads((BASE/'fixtures/paraphrases.json').read_text()):
   with self.subTest(case=case['id']):self.assertEqual(self.hub.discover(case['request'])['results'][0]['slug'],case['primary'])
 def test_conditional_alternatives_do_not_become_simultaneous_requirements(self):
  self.assertNotEqual(self.hub.discover('Draft emails if approved;otherwise do not write any email text.')['status'],'clarification_needed')
 def test_written_bounds_and_unrelated_conflicts_after_alternatives(self):
  for request in ('Use a maximum of two messages and a minimum of five messages.',
                  'Either email or phone;draft emails but never write any email text.',
                  'Draft emails if approved;otherwise do not write any email text;send emails now without accessing any external account.'):
   with self.subTest(request=request):self.assertEqual(self.hub.discover(request)['status'],'clarification_needed')
  self.assertNotEqual(self.hub.discover('Use a minimum of two messages and a maximum of five messages.')['status'],'clarification_needed')

class HistoricalTests(unittest.TestCase):
 def fixture(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name)
  profile=json.loads((ROOT/'hub/historical-evidence.json').read_text())['profiles']['functional-v1'];meta=json.loads((ROOT/profile['metadata_path']).read_text())
  for path in set(profile['evidence_files'])|set(meta['protected_hashes'])|{'hub/skill-use-reviews.json','hub/historical-evidence.json'}:
   p=root/path;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,p)
  return root
 def test_current_and_historical_statuses_are_separate(self):
  r=validate(ROOT);self.assertEqual(r['status'],'PARTIAL');self.assertEqual(r['historical_reproducibility']['status'],'PASS');self.assertEqual(r['historical_reproducibility']['result']['individual_records'],42)
 def test_evidence_tamper_fails(self):
  root=self.fixture();(root/'validation/functional-tests/outputs/icp-definer.md').write_text('tampered');self.assertEqual(validate(root,object_root=ROOT)['status'],'FAIL')
 def test_source_drift_cannot_be_hidden_by_snapshot_success(self):
  root=self.fixture();p=root/'skills-library/gtm-strategy/icp-definer/SKILL.md';p.write_text(p.read_text()+'\nchange');r=validate(root,object_root=ROOT)
  self.assertEqual(r['status'],'FAIL');self.assertEqual(r['historical_reproducibility']['status'],'PASS');self.assertEqual(r['current_compatibility']['status'],'FAIL')
 def test_missing_commit_is_blocked(self):
  root=self.fixture();p=root/'hub/historical-evidence.json';v=json.loads(p.read_text());v['profiles']['functional-v1']['snapshot_ref']='0'*40;p.write_text(json.dumps(v));self.assertEqual(validate(root,object_root=ROOT)['status'],'BLOCKED')
 def test_unsafe_profile_path_rejected(self):
  root=self.fixture();p=root/'hub/historical-evidence.json';v=json.loads(p.read_text());v['profiles']['functional-v1']['evidence_directory']='../escape';p.write_text(json.dumps(v));self.assertEqual(validate(root,object_root=ROOT)['status'],'FAIL')
 def test_malformed_profile_fields_fail_cleanly(self):
  for value in (None,[],42,{}):
   root=self.fixture();p=root/'hub/historical-evidence.json';v=json.loads(p.read_text());v['profiles']['functional-v1']['evidence_directory']=value;p.write_text(json.dumps(v))
   with self.subTest(value=value):self.assertEqual(validate(root,object_root=ROOT)['status'],'FAIL')
 def test_checker_and_standing_policy_drift_rejected(self):
  for name in ('validation/functional-tests/check_evidence.py','hub/skill-use-reviews.json'):
   root=self.fixture();p=root/name;p.write_text(p.read_text()+'\nchange');self.assertEqual(validate(root,object_root=ROOT)['status'],'FAIL')

class NewApplicationTests(unittest.TestCase):
 def test_six_new_runs_bind_twelve_complete_and_one_partial_skill(self):
  from importlib.util import spec_from_file_location,module_from_spec
  spec=spec_from_file_location('phase61_evidence',BASE/'scripts/check_evidence.py');m=module_from_spec(spec);spec.loader.exec_module(m);r=m.validate()
  self.assertEqual((r['applications'],r['distinct_complete_skills'],r['distinct_partial_skills']),(13,12,1))
 def test_partial_proof_requirement_cannot_be_promoted_by_manifest(self):
  from hub.multi_skill import check_run
  with tempfile.TemporaryDirectory() as tmp:
   target=Path(tmp)/'copy';shutil.copytree(BASE/'applications/run-3',target);p=target/'run.json';v=json.loads(p.read_text());v['status']='PASS';p.write_text(json.dumps(v))
   with self.assertRaises((ValueError,PermissionError)):check_run(Hub(),target,minimum=2)
