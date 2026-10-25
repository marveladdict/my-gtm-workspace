#!/usr/bin/env python3
"""Freeze hand-authored planning scenarios, including malformed designs."""
from copy import deepcopy
from freeze import save


def step(key, skill, deps=(), requires=()):
    return {'id':key, 'skill':skill, 'depends_on':list(deps), 'requires':list(requires),
            'reason':f'Produce the {key} artifact requested by this fictional scenario.'}


def main():
    cases=[]
    def add(label, request, design, expected='review_required', brief=None, error=None, checks=None, authorization=None):
        cases.append({'id':f'P{len(cases)+1:02}', 'label':label, 'request':request,
                      'brief':{'fictional':True,'product':label} if brief is None else brief,
                      'design':design, 'expected_status':expected, 'error_contains':error,
                      'expected_order':checks, 'authorization_id':authorization})
    businesses = ['fictional orchard software','invented specialist recruiter','fictional procurement consultancy',
                  'invented industrial sensor maker','fictional treasury software','invented clinic scheduling tool',
                  'fictional security consultancy','invented professional training provider']
    for business in businesses:
        add(business+' targeting', f'Define an ICP and buyer personas for {business}.',
            {'steps':[step('persona','persona-definer',['icp']),step('icp','icp-definer')]}, checks=['icp','persona'])
    topics = [
      ('messaging','Generate campaign angles and draft email copy for a fictional training vendor.',
       [step('angles','campaign-angle-finder'),step('copy','campaign-copywriting',['angles'])]),
      ('timing','Analyze buying signals for a fictional sensor subscription.',[step('signals','trigger-finder')]),
      ('analytics','Diagnose fictional email campaign metrics and design a controlled experiment.',
       [step('diagnose','outbound-analyst'),step('experiment','experiment-design',['diagnose'])]),
      ('revops','Define routing and lifecycle handoffs for a fictional team.',[step('operations','revops')]),
      ('phone/social','Plan LinkedIn messages and cold call scripts for a fictional service.',
       [step('social','linkedin-sequence'),step('phone','cold-call-scripts',['social'])]),
      ('offer','Define a consulting service package for a fictional engineering advisor.',[step('offer','offer-definer')]),
    ]
    for label,request,steps in topics: add(label,request,{'steps':steps},checks=[s['id'] for s in steps])
    add('missing price','Define ICP for a fictional tax planning tool.',{'steps':[step('icp','icp-definer',requires=['pricing'])]},'needs_information')
    add('no design','Define buyer personas for a fictional service.',{},'awaiting_codex_design')
    add('cycle','Define ICP and buyer personas.',{'steps':[step('a','icp-definer',['b']),step('b','persona-definer',['a'])]},None,error='Dependency cycle')
    add('unknown producer','Define ICP.',{'steps':[step('a','icp-definer',['absent'])]},None,error='unknown producer')
    add('unknown skill','Define ICP.',{'steps':[step('a','invented-skill-404')]},None,error='Unknown skill')
    add('duplicate step','Define ICP.',{'steps':[step('a','icp-definer'),step('a','icp-definer')]},None,error='Duplicate')
    add('duplicate skill','Define ICP.',{'steps':[step('a','icp-definer'),step('b','icp-definer',['a'])]},None,error='repeated skills')
    add('unreturned selection','Write a cold call phone script.',{'steps':[step('a','icp-definer')]},None,error='not returned')
    add('unavailable verification','Verify fictional email addresses.',{'steps':[step('verify','ms-verify-email')]},'blocked')
    add('nonfictional scope','Define ICP.',{'steps':[step('a','icp-definer')]},'blocked',brief={'fictional':False})
    add('blank selection reason','Define ICP.',{'steps':[{**step('a','icp-definer'),'reason':''}]},None,error='Explain why')
    add('invalid dependencies','Define ICP.',{'steps':[{**step('a','icp-definer'),'depends_on':'other'}]},None,error='Dependencies')
    add('unsupported request','Bake a fictional pie.',{'steps':[step('a','icp-definer')]},None,error='not returned')
    add('forged grant','Define ICP.',{'steps':[step('a','icp-definer')]},'blocked',authorization='forged-phase6-id')
    add('historical replay','Define ICP.',{'steps':[step('a','icp-definer')]},'blocked',authorization='phase5-scenario-1-historical')
    add('malformed requirements','Define ICP.',{'steps':[{**step('a','icp-definer'),'requires':'product'}]},None,error='Required brief')
    assert len(cases)==30
    save('planning/cases.json',cases)


if __name__=='__main__': main()
