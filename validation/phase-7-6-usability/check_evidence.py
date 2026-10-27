#!/usr/bin/env python3
"""Read-only Phase 7.6 preservation, measurement and pending-demo audit."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from hub.workbench import Workbench
from hub.skill_use import document_hash


def load(path):return json.loads(path.read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    baseline=load(HERE/'baseline.json')
    assert baseline['base_commit']=='4124294954af240772fc0147343f69fa17e7166e'
    assert subprocess.check_output(['git','rev-parse',baseline['base_commit']+'^{tree}'],cwd=ROOT,text=True).strip()=='d09a03fa2228c315f973a03567fbd7b231851792'
    for name,digest in baseline['protected_files'].items():assert sha(ROOT/name)==digest,name
    assert len(list((ROOT/'skills-library').rglob('SKILL.md')))==158
    inventory=load(HERE/'evidence-inventory.json')
    for name,digest in inventory['sha256'].items():assert sha(ROOT/name)==digest,name
    frozen=load(HERE/'discovery-freeze.json');assert sha(HERE/'discovery-cases.json')==frozen['sha256']
    assert len(load(HERE/'discovery-cases.json')['cases'])==48
    before=load(HERE/'results/discovery-before.json')['groups'];after=load(HERE/'results/discovery-after.json')['groups']
    for key,old in before.items():
        new=after[key];assert old['fixture_sha256']==new['fixture_sha256']
        for a,b in zip(old['cases'],new['cases']):
            assert a['id']==b['id']
            for metric in ('top1','primary_top5','clarification_correct'):assert not a[metric] or b[metric]
            assert b['companion_hits']>=a['companion_hits']
    tests=load(HERE/'results/full-tests.json');assert tests['tests']==246 and tests['failed']==0 and tests['exit_code']==0
    checks={r['name']:r for r in load(HERE/'results/regression-checks.json')}
    assert all(r['exit_code']==(1 if n=='phase75-direct' else 0) for n,r in checks.items())
    historical=load(HERE/'results/phase75-reproducibility.stdout')
    assert historical['status']=='PASS' and historical['historical_reproducibility']['exit_code']==0 and historical['current_project_compatibility']['status']=='PASS'
    history=load(HERE/'results/history.stdout');assert history['historical_reproducibility']['status']=='PASS' and history['status']=='PARTIAL'
    w=Workbench(ROOT);project=load(HERE/'demo/project.json')['project_id'];state=w.load(project);folder=w.folder(project)
    assert state['status']=='AWAITING_AUTHORIZATION' and not state['records'] and not state['started'] and not state['final'] and not state['authorization_id']
    assert not state['checkpoint_log'] and not state['corrections']
    assert not any(g['run_id']==project for g in load(ROOT/'hub/workflow-authorizations.json')['grants'])
    request=load(HERE/'demo/approval-request.json');assert load(folder/state['approval_ref'])==request
    assert request['run_id']==project and request['brief_sha256']==document_hash(state['brief']) and request['design_sha256']==document_hash(w.design(state))
    reviews=load(HERE/'demo/instruction-reviews-pending.json');assert len(reviews)==len(state['steps'])==6
    for r in reviews:
        assert r['project_id']==project and r['decision']['decision']=='pending_owner_authorization' and r['complete_source_read']
        assert sha(ROOT/r['path'])==r['source_sha256']
    calls=[json.loads(l) for l in gzip.open(HERE/'demo/commands.jsonl.gz','rt')]
    assert len(calls)==6 and all(c['exit_code']==c['expected_exit_code'] for c in calls)
    assert calls[-1]['exit_code']==2 and calls[-1]['argv'][-2:]==[project,'icp']
    fixture=load(HERE/'demo/software-fixtures/append-only-correction.json');assert fixture['original_unchanged'] and fixture['already_started_input_unchanged'] and fixture['original_sha256_before']==fixture['original_sha256_after']
    return {'status':'PASS','engineering_tests':246,'new_tests':35,'unchanged_imports':158,'prior_protected_files_unchanged':len(baseline['protected_files']),'phase76_inventory_files':len(inventory['sha256']),'frozen_discovery_cases':48,'actual_cli_calls':6,'new_project':project,'project_validation':w.validate(project),'demonstration':'AWAITING_AUTHORIZATION; zero imported applications','overall_phase76':'PARTIAL','historical_limits':'Phase75 direct code-pin FAIL; frozen reproduction/current project PASS. Older controller PARTIAL; no outcomes rewritten.'}

if __name__=='__main__':
    try:print(json.dumps(validate(),indent=2))
    except (AssertionError,KeyError,ValueError,OSError) as exc:
        print('Phase 7.6 evidence check failed: '+repr(exc),file=sys.stderr);raise SystemExit(1)
