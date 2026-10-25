"""Real CLI responses against immutable expectations; no answer generation."""
import json,subprocess,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'validation/phase-6-1'
def evaluate(label):
 freeze=json.loads((BASE/'fixtures/freeze.json').read_text())
 for name,h in freeze['files'].items():assert hashlib.sha256((BASE/name).read_bytes()).hexdigest()==h
 result={}
 for name in ('conflicts','paraphrases','original-conflicts','original-D015'):
  rows=[]
  for case in json.loads((BASE/f'fixtures/{name}.json').read_text()):
   args=[sys.executable,'-B','scripts/hub.py','discover',case['request'],'--json'];p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
   assert p.returncode==0,p.stderr;v=json.loads(p.stdout);ranked=[r['slug'] for r in v['results']]
   rows.append({'id':case['id'],'command':args,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'ranked':ranked,'status':v['status']})
  result[name]=rows
 out=BASE/'results';out.mkdir(exist_ok=True);(out/f'{label}.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:{'cases':len(v),'clarification':sum(r['status']=='clarification_needed' for r in v),'recommendations':sum(len(r['ranked']) for r in v)} for k,v in result.items()},indent=2))
if __name__=='__main__':evaluate(sys.argv[1])
