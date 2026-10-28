"""Audit owner cp-2 response and distinct pending body-structure checkpoint."""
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
 first,second,third=state['checkpoints'];saved=read(BASE/'cp-2-response.json');pending=read(BASE/'pending-checkpoint.json')
 expected='''Approve cp-2 Option 1.

Subject: onboarding delay themes

Opener: “{{first_name}}, would grouping recurring onboarding delays at {{company_name}} into themes help your team review repeated handoffs?”

Record this approval for checkpoint cp-2 and proceed to cp-3 for the email body structure.

Keep all claims hypothetical. Do not send emails or merge PR #13.'''
 assert first['response']['decision']=='confirm' and first['id']=='cp-1'
 assert second==saved and second['response']['text']==expected
 assert second['response']['decision']=='confirm' and second['response']['checkpoint']=='cp-2'
 assert second['request_sha256']==second['response']['request_sha256']=='259210f8c3ac1e777defed5d89b94fc12333bb7dc1f9ffb1ca1427625d20960c'
 assert read(folder/second['response_path'])==second['response']
 original=read(folder/second['path']);assert original['response'] is None and original['request']==second['request']
 # Prior milestone's pending snapshot remains true for that time; do not rewrite
 # its live-state checker or fabricate a response in its historical capture.
 old=read(BASE.parent/'application-02/pending-checkpoint.json');assert old==original
 assert third==pending and third['id']=='cp-3' and third['response'] is None and third['step']=='copy'
 assert third['request_sha256']=='38ac23ae53ea21013c23e39c041fbf62444a7294317192001fbdfb84088f52f2'
 assert read(folder/third['path'])==third and w.status(PROJECT)['pending_checkpoint']==third
 opener='{{first_name}}, would grouping recurring onboarding delays at {{company_name}} into themes help your team review repeated handoffs?'
 assert 'Approved subject: onboarding delay themes' in third['request'] and 'Approved first line: '+opener in third['request']
 assert 'Would a fictional example be useful?' in third['request'] and 'Does that reflect how your team reviews handoffs?' in third['request']
 assert 'Case study/proof: NONE supplied.' in third['request'] and 'Specifically line: NO.' in third['request'] and 'PS line: NO.' in third['request']
 assert set(state['records'])=={'icp','persona','offer','angles','experiment'} and state['final'] is None
 assert 'copy' not in state['records'] and 'qa' not in state['started']
 screen=read(BASE/'body-proposal-screening.json');assert len(screen['strings'])==5
 assert screen['spam_checker_sha256']==digest(ROOT/'skills-library/deliverability/spam-word-checker/SKILL.md')
 assert all(not row['banned_literal_hits'] and not row['em_dash'] for row in screen['strings'])
 baseline=read(BASE.parent/'baseline.json')
 for p,h in baseline['protected_sha256'].items():assert digest(ROOT/p)==h,p
 calls=[json.loads(s) for s in gzip.decompress((BASE/'commands.jsonl.gz').read_bytes()).decode().splitlines()]
 assert len(calls)==5 and all(c['returncode']==0 for c in calls)
 assert [c['argv'][4] for c in calls]==['respond','begin','checkpoint','resume','validate']
 assert w.validate(PROJECT)['status']=='PASS'
 return {'status':'PASS','cp-2':'Exact owner-approved subject/opener recorded and request-hash bound','cp-3':'Body structure requested; no response inferred','new_cli_calls':5,'cumulative_cli_calls':32,'owner_method_confirmations':2,'recorded_methods':5,'complete_journey':False,'copy_and_final_strategy':'Not yet recorded','commercial_effectiveness':'UNVERIFIED'}
if __name__=='__main__':print(json.dumps(check(),indent=2))
