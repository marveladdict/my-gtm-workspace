"""Save actual inputs and bind Codex-authored outputs; generates no GTM answers."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from hub.multi_skill import digest,check_run
from hub.skill_use import require_run_capability
from hub.engine import Hub
BASE=ROOT/'validation/phase-6-1/applications'
def load(p):return json.loads(p.read_text())
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def anchor(p):
 a=re.findall(r'^Handoff anchor: (.+)$',p.read_text(),re.M);assert len(a)==1;return a[0]
def auth(run,s):
 b=load(run/'brief.json');d=load(run/'design.json');r=load(run/'authorization.json')
 return require_run_capability(ROOT,s['skill_id'],r['authorization_id'],run_id=r['run_id'],run_dir=run,objective=b['objective'],brief=b,design=d)
def handoff(run,producer,consumer):
 p=run/f'applications/{producer}/output.md';a=anchor(p)
 return {'producer':producer,'consumer':consumer,'source_artifact':str(p.relative_to(run)),'source_sha256':digest(p),'source_excerpt':a,'consumer_excerpt':a,'data_used':'Full actual upstream output,not a planned template.','transformation':'Apply the next original method to the specific upstream decision and evidence limits.','omissions':'No real external evidence,accounts or operations.','uncertainties':['Synthetic inputs do not validate real demand or effectiveness.','No independent semantic review.']}
def start(run,key):
 s=next(s for s in load(run/'plan.json')['steps'] if s['id']==key);auth(run,s);p=run/f'applications/{key}/input.json';assert not p.exists()
 uses=[handoff(run,x,key) for x in s['depends_on']]
 save(p,{'brief_sha256':digest(run/'brief.json'),'brief':load(run/'brief.json'),'handoffs':uses,'upstream_outputs':{x:(run/f'applications/{x}/output.md').read_text() for x in s['depends_on']}});print(run.name,key,'input saved')
def finish(run,key):
 s=next(s for s in load(run/'plan.json')['steps'] if s['id']==key);review=auth(run,s);folder=run/f'applications/{key}';inputs=load(folder/'input.json');assessment=load(folder/'assessment.json');text=(folder/'output.md').read_text()
 for u in inputs['handoffs']:assert u['consumer_excerpt'] in text
 for m in assessment['method_requirements_followed']:assert m['output_excerpt'] in text
 record={k:s[k] for k in ('skill_id','path','source_sha256','reason')};record.update(step=key,review=review['decision'],actual_execution='Codex read the complete original,then saved brief and actual upstream artifacts,and authored the output in this conversation. Utilities only save/hash/check.',input={'path':f'applications/{key}/input.json','sha256':digest(folder/'input.json')},output={'path':f'applications/{key}/output.md','sha256':digest(folder/'output.md')},handoffs=inputs['handoffs'],evaluation_method='same-model,not independent',**assessment);save(folder/'record.json',record);print(run.name,key,record['status'])
def synthesis(run):
 steps=load(run/'plan.json')['steps'];save(run/'synthesis-input.json',{'brief_sha256':digest(run/'brief.json'),'contributions':[handoff(run,s['id'],'final-strategy') for s in steps],'outputs':{s['id']:(run/f"applications/{s['id']}/output.md").read_text() for s in steps}})
def finalize(run):
 steps=load(run/'plan.json')['steps'];statuses=[load(run/f"applications/{s['id']}/record.json")['status'] for s in steps]
 save(run/'run.json',{'operator':'Codex','status':'PARTIAL' if 'PARTIAL' in statuses else 'PASS','external_actions':[],'imported_code_executed':False,'applications':[{'step':s['id'],'record':f"applications/{s['id']}/record.json"} for s in steps],'final_deliverable':{'path':'strategy.md','sha256':digest(run/'strategy.md')},'synthesis_input':{'path':'synthesis-input.json','sha256':digest(run/'synthesis-input.json')}})
if __name__=='__main__':
 action=sys.argv[1];key=sys.argv[2] if len(sys.argv)>2 else None
 for run in sorted(BASE.glob('run-*')):
  if key and not any(s['id']==key for s in load(run/'plan.json')['steps']):continue
  {'start':start,'finish':finish}[action](run,key) if action in ('start','finish') else {'synthesis':synthesis,'finalize':finalize}[action](run)
