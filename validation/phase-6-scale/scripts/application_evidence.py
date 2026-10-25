#!/usr/bin/env python3
"""Bind manually authored outputs to actual inputs; never authors GTM content.

Start a step before Codex writes its output. Finish only after reading/reviewing
the saved result. Archive policy is an explicit reviewed operation, not input data.
"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from hub.engine import Hub
from hub.multi_skill import digest,check_run
from hub.skill_use import require_run_capability

BASE=ROOT/'validation/phase-6-scale/applications'


def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def load(path):return json.loads(path.read_text())


def anchor(path):
    matches=re.findall(r'^Handoff anchor: (.+)$',path.read_text(),re.M)
    if len(matches)!=1:raise ValueError('Exactly one authored handoff anchor required: '+str(path))
    return matches[0]


def authorize(run,spec):
    brief=load(run/'brief.json');design=load(run/'design.json');receipt=load(run/'authorization.json')
    return require_run_capability(ROOT,spec['skill_id'],receipt['authorization_id'],run_id=receipt['run_id'],
                                  run_dir=run,objective=brief['objective'],brief=brief,design=design)


def start(run,step):
    plan=load(run/'plan.json');spec=next(s for s in plan['steps'] if s['id']==step)
    authorize(run,spec)
    target=run/'applications'/step/'input.json'
    if target.exists():raise ValueError('Input exists; do not silently overwrite an application.')
    handoffs=[];upstream={}
    for producer in spec['depends_on']:
        source=run/f'applications/{producer}/output.md';key=anchor(source)
        upstream[producer]=source.read_text()
        handoffs.append({'producer':producer,'consumer':step,'source_artifact':str(source.relative_to(run)),
                         'source_sha256':digest(source),'source_excerpt':key,'consumer_excerpt':key,
                         'data_used':f'Actual {producer} output in upstream_outputs, including the selected anchor.',
                         'transformation':{'persona':'Turn company fit into role-specific pain, authority and KPI hypotheses.',
                                           'offer':'Turn selected account/role constraints into scope and outcome language.',
                                           'triggers':'Use the audience, role and bounded offer to prioritize event relevance.'}[step],
                         'omissions':'No fabricated market evidence, authority, contact volumes or observed performance.',
                         'uncertainties':load(run/'brief.json')['unknowns']})
    dump(target,{'brief_sha256':digest(run/'brief.json'),'brief':load(run/'brief.json'),
                 'handoffs':handoffs,'upstream_outputs':upstream,
                 'application_scope':'Current Codex reading and fictional text reasoning only; this script generated no GTM output.'})
    print(run.name,step,'input saved;',[(h['producer'],h['source_excerpt']) for h in handoffs])


def finish(run,step):
    plan=load(run/'plan.json');spec=next(s for s in plan['steps'] if s['id']==step);review=authorize(run,spec)
    folder=run/'applications'/step;inputs=load(folder/'input.json');output=folder/'output.md';text=output.read_text()
    for use in inputs['handoffs']:
        if use['consumer_excerpt'] not in text:raise ValueError('No actual downstream anchor reuse: '+use['producer'])
    # Authors supply concrete review findings separately; no inferred semantic pass.
    assessment=load(folder/'assessment.json')
    requirements=assessment['method_requirements_followed']
    for requirement in requirements:
        if requirement['output_excerpt'] not in text:raise ValueError('Missing method evidence')
    record={k:spec[k] for k in ('skill_id','path','source_sha256','reason')}
    record.update(step=step,review=review['decision'],
      actual_execution='Codex read the complete original in this conversation, then the saved fictional brief and upstream text, and authored this output. Utilities save/hash/validate artifacts only.',
      input={'path':str((folder/'input.json').relative_to(run)),'sha256':digest(folder/'input.json')},
      output={'path':str(output.relative_to(run)),'sha256':digest(output)},
      handoffs=inputs['handoffs'],evaluation_method='same-model assessment; not independent',**assessment)
    dump(folder/'record.json',record)
    print(run.name,step,record['status'])


def synthesis(run):
    plan=load(run/'plan.json');contributions=[]
    for spec in plan['steps']:
        step=spec['id'];source=run/f'applications/{step}/output.md';key=anchor(source)
        contributions.append({'producer':step,'consumer':'final-strategy','source_artifact':str(source.relative_to(run)),
            'source_sha256':digest(source),'source_excerpt':key,'consumer_excerpt':key,
            'data_used':f'Actual {step} output supplied in full as synthesis input.',
            'transformation':'Combine the selected account/role/offer/timing hypotheses into an actionable fictional review plan.',
            'omissions':'No external execution, verified contacts, customer proof or measured effectiveness.',
            'uncertainties':load(run/'brief.json')['unknowns']})
    dump(run/'synthesis-input.json',{'brief_sha256':digest(run/'brief.json'),'contributions':contributions,
                                    'outputs':{s['id']:(run/f"applications/{s['id']}/output.md").read_text() for s in plan['steps']}})


def finalize(run):
    plan=load(run/'plan.json');text=(run/'strategy.md').read_text()
    inputs=load(run/'synthesis-input.json')
    for use in inputs['contributions']:
        if use['consumer_excerpt'] not in text:raise ValueError('Final strategy omits '+use['producer'])
        source=run/use['source_artifact']
        if use['source_sha256']!=digest(source) or inputs['outputs'][use['producer']]!=source.read_text():raise ValueError('Synthesis source drift')
    apps=[{'step':s['id'],'record':f"applications/{s['id']}/record.json"} for s in plan['steps']]
    dump(run/'run.json',{'operator':'Codex','status':'PASS','external_actions':[],'imported_code_executed':False,
         'applications':apps,'final_deliverable':{'path':'strategy.md','sha256':digest(run/'strategy.md')},
         'synthesis_input':{'path':'synthesis-input.json','sha256':digest(run/'synthesis-input.json')}})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['start','finish','synthesis','finalize']);p.add_argument('step',nargs='?');p.add_argument('--run',choices=[f'run-{n}' for n in range(1,9)]);args=p.parse_args()
    for run in [BASE/args.run] if args.run else sorted(BASE.glob('run-*')):
        if args.action=='start':start(run,args.step)
        elif args.action=='finish':finish(run,args.step)
        elif args.action=='synthesis':synthesis(run)
        else:finalize(run)
