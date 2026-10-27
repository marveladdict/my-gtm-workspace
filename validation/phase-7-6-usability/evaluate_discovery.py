#!/usr/bin/env python3
"""Current engine against immutable new and prior discovery expectations."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from hub.engine import Hub

def fixtures():
    files = ['discovery-cases.json',
             'validation/discovery-improvements/original-cases.json',
             'validation/discovery-improvements/new-cases.json',
             'validation/phase-6-scale/discovery/cases.json',
             'validation/phase-6-scale/discovery/holdout.json',
             'validation/phase-6-1/fixtures/paraphrases.json',
             'validation/phase-6-1/fixtures/conflicts.json',
             'validation/phase-6-1/fixtures/original-conflicts.json']
    for filename in files:
        path = HERE/filename if filename == 'discovery-cases.json' else ROOT/filename
        raw = path.read_bytes()
        if filename == 'discovery-cases.json':
            assert hashlib.sha256(raw).hexdigest() == json.loads((HERE/'discovery-freeze.json').read_text())['sha256']
        data = json.loads(raw)
        rows = data if isinstance(data, list) else list(data['cases'])
        if isinstance(data, dict):
            rows += [dict(id=f'negative-{i}',request=q,primary=None,relevant=[],expected='abstain')
                     for i,q in enumerate(data.get('negative_cases',[]))]
        yield filename, hashlib.sha256(raw).hexdigest(), rows

def evaluate(label):
    hub=Hub(ROOT); groups={}; raw_results={}
    for filename, checksum, cases in fixtures():
        rows=[]
        for i,c in enumerate(cases):
            actual=hub.discover(c['request'],limit=5)
            selected=[r['slug'] for r in actual['results']]
            primary=c.get('primary',c.get('primary_expected'))
            expected=c.get('expected','rank')
            if isinstance(expected,list): expected='rank'
            if 'should_clarify' in c: expected='clarify' if c['should_clarify'] else ('rank' if primary else 'not_clarify')
            # Original-conflicts is a list of conflicting requests, not silent negatives.
            if filename.endswith('original-conflicts.json'): expected='clarify'
            required=c.get('required_complements',[])
            targets=set(c.get('expected',[]) if isinstance(c.get('expected'),list) else []) | ({primary} if primary else set()) | set(required)
            relevant=set(c.get('relevant',c.get('expected',[]) if isinstance(c.get('expected'),list) else []))
            if primary: relevant.add(primary)
            rows.append({'id':c.get('id',str(i)), 'request':c['request'], 'primary':primary,
                         'expected':expected, 'selected':selected, 'status':actual['status'],
                         'top1':bool(primary and selected and selected[0]==primary),
                         'primary_top5':bool(primary and primary in selected),
                         'target_hits':len(targets & set(selected)), 'target_count':len(targets),
                         'companion_hits':len(set(required)&set(selected)), 'companion_count':len(required),
                         'irrelevant':sorted(set(selected)-relevant),
                         'clarification_correct':(actual['status']=='clarification_needed') == (expected=='clarify'),
                         'abstention_correct':not selected if expected=='abstain' else None})
            raw_results[filename+':'+str(c.get('id',i))]=actual
        positives=[r for r in rows if r['primary']]
        def ratio(n,d):return {'numerator':n,'denominator':d,'percent':round(100*n/d,2) if d else None}
        metrics={'top_one_accuracy':ratio(sum(r['top1'] for r in positives),len(positives)),
                 'primary_top_five':ratio(sum(r['primary_top5'] for r in positives),len(positives)),
                 'top_five_recall':ratio(sum(r['target_hits'] for r in rows),sum(r['target_count'] for r in rows)),
                 'required_companion_recall':ratio(sum(r['companion_hits'] for r in rows),sum(r['companion_count'] for r in rows)),
                 'irrelevant_recommendations':ratio(sum(len(r['irrelevant']) for r in rows),sum(len(r['selected']) for r in rows)),
                 'clarification_accuracy':ratio(sum(r['clarification_correct'] for r in rows),len(rows)),
                 'negative_abstention':ratio(sum(r['abstention_correct'] is True for r in rows),sum(r['expected']=='abstain' for r in rows))}
        groups[filename]={'fixture_sha256':checksum,'metrics':metrics,'cases':rows}
    (HERE/'results'/f'discovery-{label}.json').write_text(json.dumps({'label':label,'groups':groups},indent=2)+'\n')
    (HERE/'results'/f'discovery-{label}-raw.json.gz').write_bytes(gzip.compress(json.dumps(raw_results).encode(),mtime=0))
    print(json.dumps({k:v['metrics'] for k,v in groups.items()},indent=2))

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in {'before','after'}:raise SystemExit('Use before or after')
    evaluate(sys.argv[1])
