#!/usr/bin/env python3
"""Read-only Phase 6 integrity checker; does not regenerate GTM content."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from hub.engine import Hub
from hub.multi_skill import check_run,digest,prepare

BASE=ROOT/'validation/phase-6-scale'


def load(path):return json.loads(path.read_text())


def validate():
    freeze=load(BASE/'reports/freeze-manifest.json');baseline=load(BASE/'reports/baseline.json');hub=Hub()
    for path,sha in freeze['files'].items():
        if digest(ROOT/path)!=sha:raise ValueError('Frozen expectation changed: '+path)
    for path,sha in baseline['protected_sha256'].items():
        if digest(ROOT/path)!=sha:raise ValueError('Protected source/history changed: '+path)
    cases=load(BASE/'discovery/cases.json');assert len(cases)==120
    for label,fixtures in (('initial',cases),('post-fix',cases),('holdout',load(BASE/'discovery/holdout.json'))):
        rows=load(BASE/f'discovery/{label}-raw.json');assert len(rows)==len(fixtures)
        for case,row in zip(fixtures,rows):
            assert case['id']==row['id'] and row['raw']['returncode']==0
            assert row['raw']['command'][-2:]==[case['request'],'--json']
            assert [r['slug'] for r in json.loads(row['raw']['stdout'])['results']]==row['ranked']
        metrics=load(BASE/f'discovery/{label}-metrics.json')
        assert metrics['top_one_hits']==sum(r['top_one'] for r in rows)
    assert [r['ranked'] for r in load(BASE/'discovery/initial-raw.json')]==[r['ranked'] for r in load(BASE/'discovery/post-fix-raw.json')]
    for label in ('initial','post-fix'):
        rows=load(BASE/f'planning/{label}-results.json');assert len(rows)==30 and all(r['status']=='PASS' for r in rows)
    registry=load(ROOT/'hub/workflow-authorizations.json')
    old=json.loads(subprocess.check_output(['git','show',baseline['main_commit']+':hub/workflow-authorizations.json'],cwd=ROOT,text=True))
    assert registry['grants'][:len(old['grants'])]==old['grants']
    checks={};content={}
    for n in range(1,9):
        run=BASE/f'applications/run-{n}';checks[run.name]=check_run(hub,run)
        plan=load(run/'plan.json');brief=load(run/'brief.json');design=load(run/'design.json');receipt=load(run/'authorization.json')
        grant=next(g for g in registry['grants'] if g['authorization_id']==receipt['authorization_id'])
        assert grant['state']=='archived' and grant['capabilities']==['historical_validation']
        replay=prepare(hub,brief['objective'],brief,design,authorization_id=receipt['authorization_id'],run_id=receipt['run_id'],run_dir=run)
        assert replay['status']=='blocked' and all(s['execution_status']=='not_executed' for s in replay['steps'])
        for step in plan['steps']:
            inputs=load(run/f"applications/{step['id']}/input.json")
            for producer,text in inputs['upstream_outputs'].items():assert text==(run/f'applications/{producer}/output.md').read_text()
        for role in ('icp','persona'):
            text=(run/f'applications/{role}/output.md').read_text()
            rows=re.findall(r'^\| .+? \| ([1-5]) \| ([1-5]) \| ([1-5]) \| ([1-5]) \| (\d+) \|$',text,re.M)
            assert len(rows)==3 and all(sum(map(int,row[:4]))==int(row[4]) for row in rows)
        offer=(run/'applications/offer/output.md').read_text()
        subjects=re.findall(r'^Subject [123]: (.+)$',offer,re.M);assert len(subjects)==3 and all(5<=len(s.split())<=7 for s in subjects)
        opener=re.search(r'^Email opener: (.+)$',offer,re.M).group(1);assert len([s for s in opener.split('.') if s.strip()])==2
        linkedin=re.search(r'^LinkedIn: (.+)$',offer,re.M).group(1);assert len(linkedin)<=80
        triggers=(run/'applications/triggers/output.md').read_text();assert len(re.findall(r'^\| T[1-5] ',triggers,re.M))==5
        evaluation=load(run/'evaluation.json');assert evaluation['total']==sum(v['score'] for v in evaluation['scores'].values())
        assert set(evaluation['scores'])==set(load(BASE/'reports/frozen-rubric.json')['dimensions'])
        content[run.name]={'scored_hypotheses':6,'subject_words':[len(s.split()) for s in subjects],'linkedin_chars':len(linkedin),'trigger_cards':5,'same_model_score':evaluation['total']}
    load_results=load(BASE/'stress/warm-results.json')
    assert [(r['layer'],r['requests']) for r in load_results['batches']]==[(layer,size) for layer in ('discovery','planning') for size in (10,50,120,500)]
    assert all(r['failure_count']==0 and r['inconsistent_repeated_inputs']==0 for r in load_results['batches'])
    assert all(r['consistent'] for r in load_results['explicit_repeat_test'])
    return {'status':'PASS','protected_files_unchanged':len(baseline['protected_sha256']),
            'unchanged_imported_skills':len(hub.rows),'frozen_files':len(freeze['files']),
            'workflows':checks,'content_checks':content,
            'skill_applications':sum(v['applications'] for v in checks.values()),
            'skill_handoffs':sum(v['handoffs'] for v in checks.values()),
            'final_contributions':sum(v['final_contributions'] for v in checks.values()),
            'limits':'Hashes,full upstream snapshots,literal excerpts,arithmetic and formatting only. Semantic scores are same-model assessments; no independent or market validation.'}


if __name__=='__main__':print(json.dumps(validate(),indent=2))
