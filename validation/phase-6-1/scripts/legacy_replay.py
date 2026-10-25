"""Current CLI evaluation of immutable Phase6 inputs;old evidence never rewritten."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'validation/phase-6-1'
cases=json.loads((ROOT/'validation/phase-6-scale/discovery/cases.json').read_text());before=json.loads((ROOT/'validation/phase-6-scale/discovery/initial-raw.json').read_text());rows=[]
for case,old in zip(cases,before):
 args=[sys.executable,'-B','scripts/hub.py','discover',case['request'],'--json'];p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True);assert p.returncode==0,p.stderr;v=json.loads(p.stdout);ranked=[r['slug'] for r in v['results']]
 rows.append({'id':case['id'],'command':args,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'ranked':ranked,'old_ranked':old['ranked'],'primary_hit':bool(case['primary'] and ranked and ranked[0]==case['primary']),'irrelevant':sum(s not in case['relevant'] for s in ranked),'abstention':case['primary'] is None and not ranked,'status':v['status']})
(BASE/'results/legacy120.json').write_text(json.dumps(rows,indent=2)+'\n')
changes=[r['id'] for r in rows if r['ranked']!=r['old_ranked']]
summary={'cases':len(rows),'primary_top_one':sum(r['primary_hit'] for r in rows),'supported_cases':100,'appropriate_abstentions':sum(r['abstention'] for r in rows),'abstention_cases':20,'irrelevant':sum(r['irrelevant'] for r in rows),'recommendations':sum(len(r['ranked']) for r in rows),'changed_rankings':changes,'unexpected_rank_changes':[k for k in changes if k not in ['D015',*[f'D{i}' for i in range(116,121)]]]}
(BASE/'results/legacy120-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
