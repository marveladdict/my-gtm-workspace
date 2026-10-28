"""Recheck the actual completed fictional workflow and preserved historical limits."""
from datetime import datetime
import gzip,hashlib,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench
from hub.multi_skill import digest,local_file
from hub.skill_use import document_hash,require_run_capability
HERE=Path(__file__).parent;BASE=HERE.parent

def read(p):return json.loads(p.read_text())
def check():
 baseline=read(BASE/'baseline.json')
 for p,h in baseline['protected_sha256'].items():assert digest(ROOT/p)==h,p
 assert digest(BASE/'discovery-cases.json')==baseline['discovery_fixture_sha256']
 w=Workbench(ROOT);p=read(BASE/'project.json')['project_id'];s=w.load(p);folder=w.folder(p);checked=w.validate(p)
 assert s['status']=='PARTIAL' and checked['status']=='PASS' and checked['workflow']['status']=='PASS'
 wf=checked['workflow'];assert (wf['applications'],wf['handoffs'],wf['final_contributions'])==(7,14,7)
 assert wf['application_statuses']=={'icp':'PASS','persona':'PASS','offer':'PASS','angles':'PASS','copy':'PASS','qa':'PASS','experiment':'PARTIAL'}
 assert len(s['checkpoints'])==3 and w.status(p)['pending_checkpoint'] is None
 for n,c in enumerate(s['checkpoints'],1):
  assert c['id']==f'cp-{n}' and c['step']=='copy' and c['response']['decision']=='confirm'
  assert c['response']['checkpoint']==c['id'] and c['response']['request_sha256']==c['request_sha256']
  old=read(folder/c['path']);assert old['response'] is None and old['request']==c['request']
  assert read(folder/c['response_path'])==c['response']
  copied={Path(a['path']).name:a for a in s['records']['copy']['additional_artifacts']}
  assert (folder/copied[f'checkpoint-{n}-request.json']['path']).read_bytes()==(folder/c['path']).read_bytes()
  assert (folder/copied[f'checkpoint-{n}-response.json']['path']).read_bytes()==(folder/c['response_path']).read_bytes()
  # Preserve earlier genuine milestone snapshots rather than rewrite their tests.
  previous=BASE/f'application-{n:02d}'/'pending-checkpoint.json';assert read(previous)==old
 assert 'Approve cp-3 Option 1.' in s['checkpoints'][2]['response']['text']
 assert s['checkpoints'][2]==read(HERE/'cp-3-response.json')
 initial=read(folder/'revisions/000004/state.json');assert not initial['records'] and initial['authorization_id'] is None
 packet=read(BASE/'approval-request.json');assert packet==read(folder/initial['approval_ref'])
 assert digest(BASE/'approval-request.json')=='0edbcc295dbeab3e4065667c7002988674e1441d63513bc4eb0d4e6fa2ffc21a'
 registry=read(ROOT/'hub/workflow-authorizations.json');old=json.loads(subprocess.check_output(['git','show','a0e867b0f40c561f5e417173908be0784887b715:hub/workflow-authorizations.json'],cwd=ROOT,text=True))
 assert registry['grants'][:len(old['grants'])]==old['grants']
 grant=next(g for g in registry['grants'] if g['authorization_id']==s['authorization_id'])
 assert grant==read(HERE/'archived-grant.json') and grant['state']=='archived' and grant['capabilities']==['historical_validation']
 assert grant['plan_sha256']==digest(folder/'run/plan.json') and grant['manifest_sha256']==digest(folder/'run/run.json')
 active=read(BASE/'application-01/grant-at-application.json')
 assert (datetime.fromisoformat(active['expires_at'])-datetime.fromisoformat(active['issued_at'])).total_seconds()==48*3600
 for k,v in active.items():
  if k not in {'state','capabilities'}:assert grant[k]==v
 reviews=read(ROOT/grant['review_evidence']['path']);assert digest(ROOT/grant['review_evidence']['path'])==grant['review_evidence']['sha256']
 for binding,r in zip(grant['skills'],reviews):assert binding['review_sha256']==document_hash(r) and binding['source_sha256']==digest(ROOT/r['path'])
 # Full actual input reuse is stronger than contribution labels alone.
 for step,r in s['records'].items():
  i=read(folder/r['input']['path']);assert i['brief']==s['brief']
  for producer,v in i['upstream_outputs'].items():
   ref=s['records'][producer]['output'];assert v['reference']==ref and v['text']==(folder/ref['path']).read_text()
 draftref=copied['drafts.json'];draft=read(folder/draftref['path']);yaml=(folder/copied['variants.yaml']['path']).read_text();md=(folder/s['records']['copy']['output']['path']).read_text()
 bodies=[json.loads(line.split('body: ',1)[1]) for line in yaml.splitlines() if line.strip().startswith('body: ')]
 assert bodies==[r['body'] for r in draft['messages']] and len(bodies)==6
 subject='onboarding delay themes';opener='{{first_name}}, would grouping recurring onboarding delays at {{company_name}} into themes help your team review repeated handoffs?';cta='Would a fictional example be useful?'
 for row in draft['messages']:
  assert row['subject'] in ('',subject) and row['body'].startswith(opener) and row['body'].endswith(cta)
  assert row['body'] in md and 'fictional' in row['body'].lower() and 50<=len(row['body'].split())<=90
 lex=read(folder/copied['lexical-checks.json']['path']);assert lex['weighted_rubric_total']==63 and not lex['shipping_bar_met'] and lex['yaml_markdown_body_identity']
 assert len(lex['rows'])==9 and all(not r['literal_banned_hits'] and not r['obvious_compound_root_hits'] for r in lex['rows'])
 experiment=(folder/s['records']['experiment']['additional_artifacts'][0]['path']).read_text()
 for key in ('control_positive_reply_rate','variant_positive_reply_rate','winner','confidence','decision'):assert f'  {key}: null' in experiment
 strategy=(folder/s['final']['path']).read_bytes();assert strategy==(HERE/'harbormint-strategy.md').read_bytes()==(folder/s['export_directory']/'strategy.md').read_bytes()
 assert 'The actual experiment output is PARTIAL' in strategy.decode() and '63/100' in strategy.decode()
 archive=read(HERE/'project-archive.json')
 actual={str(q.relative_to(folder)) for q in folder.rglob('*') if q.is_file()}
 assert actual==set(archive['files']) and len(actual)==archive['count']
 for name,h in archive['files'].items():assert digest(folder/name)==h

 receipts=[]
 for part in [BASE,BASE/'application-01',BASE/'application-02',BASE/'application-03',HERE]:receipts += [json.loads(line) for line in gzip.decompress((part/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 assert len(receipts)==42 and all(r['returncode']==0 for r in receipts)
 commands=[r['argv'][4] for r in receipts];assert commands.count('record')==7 and commands.count('respond')==commands.count('checkpoint')==3 and commands.count('finalize')==1
 assert read(HERE/'command-measurements.json')['actual_total']==42
 checks=read(HERE/'checks/results.json');assert {r['name'] for r in checks if r['exit_code']}=={'phase5','phase75'}
 assert 'Ran 236 tests' in (HERE/'checks/unittest.stderr').read_text() and 'OK' in (HERE/'checks/unittest.stderr').read_text()
 history=read(HERE/'checks/history.stdout');assert history['historical_reproducibility']['status']=='PASS' and history['current_compatibility']['status']=='PARTIAL'
 milestones=read(HERE/'checks/milestone-reproducibility.json');assert len(milestones)==4 and all(r['exit_code']==0 for r in milestones)
 denials=read(HERE/'authorization-rejection-checks.json');assert all(x['denied'] for x in denials['archived_new_use']) and denials['expired_prearchive_projection']['denied']
 assert s.get('corrections',[])==[]
 return {'status':'PASS','workflow_deliverable_status':'PARTIAL','engineering_compatibility':'PARTIAL; two unchanged historical current-code checker failures','applications':7,'handoffs':14,'final_contributions':7,'separate_owner_method_confirmations':3,'actual_workbench_cli_calls':42,'canonical_project_files_verified':archive['count'],'unchanged_imported_skills':158,'source_copy_rubric':63,'shipping_bar_met':False,'authorization':'archived, historical validation only; no new application authority','external_gtm_operations':'none','commercial_effectiveness':'UNVERIFIED'}
if __name__=='__main__':print(json.dumps(check(),indent=2))
