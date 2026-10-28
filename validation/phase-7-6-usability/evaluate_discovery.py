"""Evaluate frozen cases; no rewriting of expectations."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from hub.engine import Hub
HERE=Path(__file__).parent

def evaluate():
 h=Hub(); rows=[]
 for c in json.loads((HERE/'discovery-cases.json').read_text())['cases']:
  r=h.discover(c['request']); selected=[s['slug'] for s in r['results']]
  rows.append(dict(id=c['id'],selected=selected,status=r['status'],top_one=(selected[0] if selected else None)==c['primary'],top_five=c['primary'] is None or c['primary'] in selected,companions=set(c['required'])<=set(selected),irrelevant=sorted(set(c['forbidden'])&set(selected)),clarification=r['status']==c['status']))
 return {'cases':len(rows),'top_one':sum(r['top_one'] for r in rows),'top_five':sum(r['top_five'] for r in rows),'companion_cases':sum(bool(c['required']) for c in json.loads((HERE/'discovery-cases.json').read_text())['cases']),'companion_pass':sum(r['companions'] for r in rows),'irrelevant_recommendations':sum(len(r['irrelevant']) for r in rows),'status_matches':sum(r['clarification'] for r in rows),'results':rows}
if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
