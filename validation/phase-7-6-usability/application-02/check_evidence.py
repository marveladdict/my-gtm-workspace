"""Check exact cp-1 approval and the separately pending cp-2; no method execution."""
import gzip,json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench
from hub.multi_skill import digest
BASE=Path(__file__).parent;PROJECT='p-0200dbf56b154f6d8319a4a62835baad'
def read(p):return json.loads(p.read_text())
def check():
 w=Workbench(ROOT);state=w.load(PROJECT);folder=w.folder(PROJECT)
 first,second=state['checkpoints'];saved=read(BASE/'cp-1-response.json');pending=read(BASE/'pending-checkpoint.json')
 expected='''I approve Option 1 — Repeated handoffs for checkpoint cp-1.

Use recurring onboarding delays being treated as separate incidents as the primary messaging direction for HarborMint Analytics.

Keep all claims hypothetical and avoid inventing customer evidence, operational savings, or measured outcomes.

Record my approval for cp-1 and proceed to the next mandatory Campaign Copywriting checkpoint. Do not send any emails, and do not merge PR #13.'''
 assert first==saved and first['response']['text']==expected
 assert first['response']['decision']=='confirm' and first['response']['checkpoint']=='cp-1'
 assert first['request_sha256']==first['response']['request_sha256']=='d06f7ac2a524aea9e1534a2d7c951ee6e7396e439d01f9591b18941e4a699640'
 assert read(folder/first['response_path'])==first['response']
 original=read(folder/first['path']);assert original['response'] is None and original['request']==first['request']
 assert second==pending and second['id']=='cp-2' and second['response'] is None and second['step']=='copy'
 assert read(folder/second['path'])==second
 assert second['request_sha256']=='259210f8c3ac1e777defed5d89b94fc12333bb7dc1f9ffb1ca1427625d20960c'
 assert w.status(PROJECT)['pending_checkpoint']==second
 assert set(state['records'])=={'icp','persona','offer','angles','experiment'}
 assert 'copy' not in state['records'] and 'qa' not in state['started'] and state['final'] is None
 screen=read(BASE/'copy-step-2-screening.json');assert len(screen['options'])==2
 assert screen['spam_checker_sha256']==digest(ROOT/'skills-library/deliverability/spam-word-checker/SKILL.md')
 for row in screen['options']:
  assert not row['banned_literal_hits'] and not row['em_dash'] and row['subject_words'] in (2,3)
  assert row['subject'] in second['request'] and row['opening_sentence'] in second['request']
  assert '{{first_name}}' in row['opening_sentence'] and '{{company_name}}' in row['opening_sentence']
 baseline=read(BASE.parent/'baseline.json')
 for p,h in baseline['protected_sha256'].items():assert digest(ROOT/p)==h,p
 calls=[json.loads(s) for s in gzip.decompress((BASE/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 assert len(calls)==5 and all(c['returncode']==0 for c in calls)
 assert [c['argv'][4] for c in calls]==['respond','begin','checkpoint','resume','validate']
 assert w.validate(PROJECT)['status']=='PASS'
 return {'status':'PASS','cp-1':'Owner confirmed Option 1; exact response bound to original request hash','cp-2':'Subject and opening sentence requested; no response inferred','new_cli_calls':5,'cumulative_cli_calls':27,'recorded_methods':5,'complete_journey':False,'copy_and_final_strategy':'Not yet recorded','commercial_effectiveness':'UNVERIFIED'}
if __name__=='__main__':print(json.dumps(check(),indent=2))
