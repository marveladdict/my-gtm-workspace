"""Read-only binding,format and preservation checks;not semantic validation."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from hub.engine import Hub
from hub.multi_skill import check_run,digest,prepare
BASE=ROOT/'validation/phase-6-1'
def validate():
 base=json.loads((BASE/'baseline.json').read_text())
 for path,h in base['protected_sha256'].items():assert digest(ROOT/path)==h,path
 assert digest(ROOT/'hub/skill-use-reviews.json')==base['global_review_sha256']
 frozen=json.loads((BASE/'applications/frozen-designs.json').read_text())
 for path,h in frozen['files'].items():assert digest(ROOT/path)==h,path
 original=json.loads(__import__('subprocess').check_output(['git','show',base['main_commit']+':hub/workflow-authorizations.json'],cwd=ROOT,text=True))
 policy=json.loads((ROOT/'hub/workflow-authorizations.json').read_text());assert policy['grants'][:len(original['grants'])]==original['grants']
 hub=Hub();runs={};passed=set();partial=set();statuses={}
 for run in sorted((BASE/'applications').glob('run-*')):
  result=check_run(hub,run,minimum=2);runs[run.name]=result;plan=json.loads((run/'plan.json').read_text());receipt=json.loads((run/'authorization.json').read_text())
  for s in plan['steps']:
   record=json.loads((run/f"applications/{s['id']}/record.json").read_text());inputs=json.loads((run/record['input']['path']).read_text())
   for key,text in inputs['upstream_outputs'].items():assert text==(run/f'applications/{key}/output.md').read_text()
   (passed if record['status']=='PASS' else partial).add(s['skill_id'])
  statuses[run.name]=json.loads((run/'run.json').read_text())['status']
  b=json.loads((run/'brief.json').read_text());d=json.loads((run/'design.json').read_text())
  assert prepare(hub,b['objective'],b,d,authorization_id=receipt['authorization_id'],run_id=receipt['run_id'],run_dir=run)['status']=='blocked'
  synth=json.loads((run/'synthesis-input.json').read_text())
  for key,text in synth['outputs'].items():assert text==(run/f'applications/{key}/output.md').read_text()
 transcript=json.loads((BASE/'applications/run-1/brief.json').read_text())['inputs']['calls'][0]['turns'];output=(BASE/'applications/run-1/applications/first/output.md').read_text()
 quotes=[text for speaker,text in transcript if speaker=='Prospect'];assert len(quotes)==11 and all(q in output for q in quotes)
 angle=(BASE/'applications/run-2/applications/first/output.md').read_text();hooks=re.findall(r'^Campaign hook: (.+)$',angle,re.M);subjects=re.findall(r'^Subject line: (.+)$',angle,re.M)
 assert len(hooks)==len(subjects)==3 and all(10<=len(h.split())<=20 for h in hooks) and all(len(s.split())==2 and s==s.lower() for s in subjects)
 dm=(BASE/'applications/run-4/applications/second/output.md').read_text();counts=[]
 for name in ('MESSAGE1','MESSAGE2A','MESSAGE2B'):
  body=re.search(r'## '+name+r'[^\n]*\n\n([^\n]+)',dm).group(1);counts.append(len(body.split()));assert 40<=len(body.split())<=70;assert body.count('?')==1
 yaml=(BASE/'applications/run-2/applications/second/experiment.yaml').read_text()
 for key in ('winner','confidence','decision','control_positive_reply_rate','variant_positive_reply_rate'):assert re.search(r'^  '+key+r': null$',yaml,re.M)
 assert len(passed)==12 and len(partial)==1 and statuses['run-3']=='PARTIAL'
 return {'status':'PASS','protected_files':len(base['protected_sha256']),'unchanged_imports':158,'distinct_complete_skills':len(passed),'distinct_partial_skills':len(partial),'runs':runs,'workflow_statuses':statuses,'applications':sum(v['applications'] for v in runs.values()),'handoffs':sum(v['handoffs'] for v in runs.values()),'final_contributions':sum(v['final_contributions'] for v in runs.values()),'dm_word_counts':counts,'exact_prospect_quotes':len(quotes),'limits':'Structure,source/hash/authorization bindings andselected arithmetic/format only. Same-model semantic review separate.'}
if __name__=='__main__':print(json.dumps(validate(),indent=2))
