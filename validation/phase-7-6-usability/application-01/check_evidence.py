"""Audit the first authorized HarborMint milestone without rewriting prior evidence."""
from datetime import datetime
import gzip,hashlib,json
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench
from hub.multi_skill import digest,local_file
from hub.skill_use import document_hash
HERE=Path(__file__).parent;BASE=HERE.parent

def read(p):return json.loads(p.read_text())
def check():
 baseline=read(BASE/'baseline.json')
 for p,h in baseline['protected_sha256'].items():assert digest(ROOT/p)==h,p
 approval=read(HERE/'owner-approval.json');packet=read(BASE/'approval-request.json')
 assert digest(BASE/'approval-request.json')==approval['approval_packet_sha256']=='0edbcc295dbeab3e4065667c7002988674e1441d63513bc4eb0d4e6fa2ffc21a'
 w=Workbench(ROOT);p=packet['run_id'];state=w.load(p);folder=w.folder(p)
 # Historical preauthorization check remains unchanged. Recheck its original
 # snapshot assertions against the preserved revision, not today's live state.
 prior=read(folder/'revisions/000004/state.json')
 assert not prior['records'] and not prior['started'] and prior['authorization_id'] is None and prior['status']=='AWAITING_AUTHORIZATION'
 assert packet==read(folder/prior['approval_ref'])
 grant=read(HERE/'grant-at-application.json');reviews=read(HERE/'instruction-reviews.json')
 assert grant['run_id']==p and grant['state']=='active' and grant['scope']=='fictional_text_only'
 assert (datetime.fromisoformat(grant['expires_at'])-datetime.fromisoformat(grant['issued_at'])).total_seconds()==48*3600
 assert grant['objective_sha256']==document_hash(state['objective']) and grant['brief_sha256']==document_hash(state['brief']) and grant['design_sha256']==document_hash(w.design(state))
 assert digest(ROOT/grant['review_evidence']['path'])==grant['review_evidence']['sha256']
 assert digest(ROOT/grant['owner_approval_evidence']['path'])==grant['owner_approval_evidence']['sha256']
 for binding,r in zip(grant['skills'],reviews):
  assert binding['review_sha256']==document_hash(r) and binding['source_sha256']==digest(ROOT/r['path'])
  assert r['complete_source_read'] and r['lines_read']==len((ROOT/r['path']).read_text().splitlines())
 old=json.loads(subprocess.check_output(['git','show','a0e867b0f40c561f5e417173908be0784887b715:hub/workflow-authorizations.json'],cwd=ROOT,text=True))
 registry=read(ROOT/'hub/workflow-authorizations.json');assert registry['grants'][:len(old['grants'])]==old['grants']
 current=next(g for g in registry['grants'] if g['authorization_id']==grant['authorization_id'])
 for k,v in grant.items():
  if k not in {'state','capabilities'}:assert current[k]==v
 snapshot=read(HERE/'resumed-status.json');assert snapshot['completed_steps']==5
 assert snapshot['readiness']['method']=='AWAITING_CONFIRMATION'
 cp=read(HERE/'pending-checkpoint.json');assert cp['id']=='cp-1' and cp['step']=='copy' and cp['response'] is None
 assert snapshot['pending_checkpoint']==cp
 savedcp=read(folder/cp['path']);assert savedcp==cp
 assert 'Subject/opening sentence and body structure' in cp['request']
 handoffs=0
 for step in ('icp','persona','offer','angles','experiment'):
  r=state['records'][step];assert r['status']==('PARTIAL' if step=='experiment' else 'PASS')
  for field in ('input','output'):assert digest(folder/r[field]['path'])==r[field]['sha256']
  i=read(folder/r['input']['path']);assert i['brief']==state['brief'];assert i['corrections']==[]
  for producer,v in i['upstream_outputs'].items():
   ref=state['records'][producer]['output'];assert v['reference']==ref and v['text']==(folder/ref['path']).read_text()
  for h in r['handoffs']:
   assert h['source_sha256']==state['records'][h['producer']]['output']['sha256']
   assert h['consumer_excerpt'] in (folder/r['output']['path']).read_text();handoffs+=1
 assert handoffs==10
 yaml=(folder/state['records']['experiment']['additional_artifacts'][0]['path']).read_text()
 for k in ('control_positive_reply_rate','variant_positive_reply_rate','winner','confidence','decision'):
  assert f'  {k}: null' in yaml
 for captured in read(HERE/'authorized-status.json'),snapshot:
  assert captured['readiness']['commercial']=='UNVERIFIED'
 oldcalls=[json.loads(x) for x in gzip.decompress((BASE/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 calls=[json.loads(x) for x in gzip.decompress((HERE/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 assert len(oldcalls)==7 and len(calls)==15 and all(c['returncode']==0 for c in calls)
 assert sum(c['argv'][4]=='record' for c in calls)==5
 assert not any('respond' in c['argv'] or 'finalize' in c['argv'] for c in calls)
 assert w.validate(p)['status']=='PASS'
 return {'status':'PASS','milestone':'First original copy-direction checkpoint pending','owner_authorization':'active, exact packet and seven reviewed sources, 48 hours','applications_recorded':5,'application_statuses':{'PASS':4,'PARTIAL':1},'actual_handoffs':handoffs,'actual_workbench_cli_calls_to_milestone':22,'current_method_confirmation':w.status(p)['pending_checkpoint'],'commercial_effectiveness':'UNVERIFIED','previous_grants_and_158_imports':'unchanged','full_journey':'Not complete; three original copy confirmations remain and QA/finalization have not run.'}
if __name__=='__main__':
 r=check();r['current_method_confirmation']={k:r['current_method_confirmation'][k] for k in ('id','label','request_sha256')};print(json.dumps(r,indent=2))
