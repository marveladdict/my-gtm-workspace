#!/usr/bin/env python3
"""Actual CLI evaluations. Outputs are evidence, never GTM answers/grants."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'validation/phase-6-scale'
CLI=[sys.executable,'-B',str(ROOT/'scripts/hub.py')]


def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def call(args):
    start=time.perf_counter()
    proc=subprocess.run(CLI+args,cwd=ROOT,capture_output=True,text=True,timeout=60)
    return {'command':CLI+args,'returncode':proc.returncode,'stdout':proc.stdout,
            'stderr':proc.stderr,'elapsed_seconds':time.perf_counter()-start}


def discovery(label='initial',holdout=False):
    source=BASE/'discovery'/('holdout.json' if holdout else 'cases.json')
    rows=[]
    for case in json.loads(source.read_text()):
        raw=call(['discover',case['request'],'--json'])
        response=json.loads(raw['stdout']) if raw['returncode']==0 else {}
        ranked=[r['slug'] for r in response.get('results',[])]
        primary=case['primary']
        rows.append({'id':case['id'],'raw':raw,'ranked':ranked,
                     'top_one':bool(primary and ranked and ranked[0]==primary),
                     'top_five':bool(primary and primary in ranked),
                     'complement_hits':sum(s in ranked for s in case['required_complements']),
                     'complement_required':len(case['required_complements']),
                     'irrelevant':sum(s not in case['relevant'] for s in ranked),
                     'recommendations':len(ranked),
                     'appropriate_abstention':primary is None and not ranked})
    ranked_count=sum(c['primary'] is not None for c in json.loads(source.read_text()))
    abstain_count=len(rows)-ranked_count
    summaries={
      'evaluated':len(rows),'ranked_cases':ranked_count,'expected_abstentions':abstain_count,
      'top_one_hits':sum(r['top_one'] for r in rows),'top_five_hits':sum(r['top_five'] for r in rows),
      'appropriate_abstentions':sum(r['appropriate_abstention'] for r in rows),
      'complement_hits':sum(r['complement_hits'] for r in rows),
      'complement_required':sum(r['complement_required'] for r in rows),
      'irrelevant_recommendations':sum(r['irrelevant'] for r in rows),
      'recommendations':sum(r['recommendations'] for r in rows),
      'cli_errors':sum(r['raw']['returncode']!=0 for r in rows),
      'fixtures_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'interpretation':'Strict frozen expected-subject relevance; related alternatives outside the declared set count irrelevant. Ambiguity/conflict expects clarification, proxied as zero recommendations.'}
    for metric,n,d in [('top_one_accuracy','top_one_hits',ranked_count),('top_five_recall','top_five_hits',ranked_count),
                       ('complement_recall','complement_hits',summaries['complement_required']),
                       ('abstention_rate','appropriate_abstentions',abstain_count),
                       ('irrelevant_recommendation_rate','irrelevant_recommendations',summaries['recommendations'])]:
        summaries[metric]=summaries[n]/d if d else None
    dump(BASE/'discovery'/f'{label}-raw.json',rows)
    dump(BASE/'discovery'/f'{label}-metrics.json',summaries)
    print(json.dumps(summaries,indent=2))


def planning(label='initial'):
    cases=json.loads((BASE/'planning/cases.json').read_text()); rows=[]
    scratch=ROOT/'work/phase6-planning'; scratch.mkdir(parents=True,exist_ok=True)
    for case in cases:
        dump(scratch/'brief.json',case['brief']);dump(scratch/'design.json',case['design'])
        args=['workflow-plan',case['request'],'--brief',str(scratch/'brief.json'),'--design',str(scratch/'design.json'),'--json']
        if case['authorization_id']:
            args+=['--authorization',case['authorization_id'],'--run-id','unapproved-test-run','--run-dir',str(scratch)]
        raw=call(args)
        value=json.loads(raw['stdout']) if raw['returncode']==0 else None
        if case['error_contains']:
            passed=raw['returncode']==2 and case['error_contains'] in raw['stderr'] and 'Traceback' not in raw['stderr']
        else:
            passed=raw['returncode']==0 and value['status']==case['expected_status']
            if case['expected_order']:
                passed=passed and [s['id'] for s in value['steps']]==case['expected_order']
            passed=passed and all(s['execution_status']=='not_executed' for s in value['steps']) and value['external_actions']==[]
        rows.append({'id':case['id'],'status':'PASS' if passed else 'FAIL','observed_status':value['status'] if value else None,'raw':raw})
    dump(BASE/'planning'/f'{label}-results.json',rows)
    print(json.dumps({'cases':len(rows),'passed':sum(r['status']=='PASS' for r in rows),'failed':sum(r['status']=='FAIL' for r in rows)}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('layer',choices=['discovery','planning']);p.add_argument('--label',default='initial');p.add_argument('--holdout',action='store_true');a=p.parse_args()
    discovery(a.label,a.holdout) if a.layer=='discovery' else planning(a.label)
