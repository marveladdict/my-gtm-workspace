#!/usr/bin/env python3
"""Author fixtures once, before predictions. Never changes existing frozen files."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'validation/phase-6-scale'


def save(path, value):
    path = BASE / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write('\n')


# Expected subjects come from catalog purposes and user intent, not predictions.
# Five authored phrasings per family; all businesses/inputs are invented.
GROUPS = [
 ('account-fit', 'icp-definer', ['icp-prompt-builder','icp-onboarding'], [], [
  'Define a narrow ICP for fictional inventory SaaS in Canada.',
  'Which companies should a fictional audit consultancy target first?',
  'Segment accounts for an invented logistics product by company fit.',
  'Prioritize ideal customer hypotheses for fictional laboratory software.',
  'Set account fit filters for a fictional industrial monitoring vendor.']),
 ('buyer-roles', 'persona-definer', ['persona-insights-analysis','icp-definer'], [], [
  'Identify buyer personas for a fictional document automation tool.',
  'Map economic buyers and champions for an invented training service.',
  'Which decision makers would buy fictional warehouse planning software?',
  'Define target roles and their personal KPIs for a fictional consulting offer.',
  'Describe a buying committee for a fictional procurement platform.']),
 ('recruitment', 'icp-definer', ['persona-definer','offer-definer','trigger-finder'], [], [
  'Define the employer ICP for a fictional specialist staffing firm.',
  'Which companies should an invented robotics recruiter target?',
  'Set company fit criteria for fictional actuarial recruitment services.',
  'Build an ideal customer profile for a fictional contractor placement agency.',
  'Segment accounts for a fictional niche engineering staffing business.']),
 ('copy', 'campaign-copywriting', ['personalization-hooks','sdr-outbound-rules','campaign-angle-finder'], [], [
  'Draft cold email copy for a fictional procurement tool.',
  'Write three email templates for an invented operations consultancy.',
  'Create personalized email drafts from supplied fictional account facts.',
  'Help with copywriting for fictional compliance software emails.',
  'Write a brief sales email for an invented maintenance planning product.']),
 ('angles', 'campaign-angle-finder', ['campaign-copywriting','personalization-hooks'], [], [
  'Find three distinct outreach angles for fictional payroll software.',
  'Propose alternative messaging hooks for an invented training audience.',
  'Generate campaign angles for a fictional facilities service.',
  'Compare buyer-specific hooks for an invented cost analysis offer.',
  'Develop distinct subject angles for a fictional fleet planning campaign.']),
 ('outbound', 'outbound-campaign-architect', ['campaign-copywriting','full-sequence','the-cold-email-strategist'], [], [
  'Plan sequence architecture across email and phone for fictional parts software.',
  'Design channel spacing for an invented consulting outreach sequence.',
  'Lay out multi touch campaign structure for a fictional training offer.',
  'Build a cadence with channel dependencies for fictional safety software.',
  'Plan touchpoints across channels for an invented industrial service.']),
 ('signals', 'trigger-finder', ['buying-signals-6','outbound-triggers-6','inbound-triggers-30'], ['buying-signals-6'], [
  'Which buying signals matter for fictional invoice workflow software?',
  'Explain outreach timing after a fictional company changes leadership.',
  'Prioritize trigger events for an invented robotics service.',
  'When should we reach out to fictional employers after a funding event?',
  'Choose intent signals for fictional contract review software.']),
 ('experiments', 'experiment-design', ['ab-test-setup','outbound-analyst'], [], [
  'Design a controlled test of two subject variants for fictional outreach.',
  'Specify a single variable experiment for an invented onboarding message.',
  'Set a stopping rule for a fictional split test.',
  'Plan an A/B test with fixed audiences for fictional training invitations.',
  'Compare two variants while holding the offer constant in a fictional experiment.']),
 ('analytics', 'outbound-analyst', ['email-metrics-benchmarks','closed-loop-analytics-upgrade','positive-reply-scoring','experiment-design'], ['email-metrics-benchmarks'], [
  'Diagnose fictional email campaign metrics with few meetings.',
  'Analyze why an invented outbound campaign underperformed.',
  'Find the weakest funnel stage in supplied fictional sent and reply totals.',
  'Explain dropped replies in a fictional email campaign performance report.',
  'Interpret fictional campaign statistics before changing the message.']),
 ('revops', 'revops', ['full-crm','crm-duplicate-detector'], [], [
  'Define lifecycle stages and lead ownership for a fictional business.',
  'Specify MQL to SQL handoff for an invented training vendor.',
  'Draft lead routing rules for a fictional industrial software team.',
  'Design revenue operations responsibilities for an invented consultancy.',
  'Clarify pipeline stages and lead scoring for a fictional service.']),
 ('crm', 'full-crm', ['revops','crm-duplicate-detector'], [], [
  'Map fields to synchronize a fictional CRM with a local contact table.',
  'Plan CRM sync concepts for invented contacts without connecting accounts.',
  'Explain how to push fictional contacts into a CRM under change control.',
  'Map fields between fictional HubSpot and Pipedrive schemas on paper.',
  'Design contact synchronization for an invented Salesforce schema.']),
 ('hygiene', 'crm-duplicate-detector', ['list-quality-scorecard','revops'], [], [
  'Review duplicate contacts in a fictional account table.',
  'Design deduplication rules for invented CRM rows.',
  'Explain how to identify duplicates without merging fictional records.',
  'Triage a dirty CRM fixture containing conflicting company names.',
  'Create a duplicate review checklist for invented contact records.']),
 ('verification', 'ms-verify-email', ['ms-email-waterfall'], [], [
  'Explain email verification states using fictional addresses only.',
  'Plan how to validate email addresses conceptually without provider access.',
  'Distinguish email validation outcomes in a fictional dataset.',
  'Describe a verify email workflow on paper for invented contacts.',
  'Teach verification of email addresses without checking real mailboxes.']),
 ('deliverability', 'email-deliverability-audit', ['deliverability-incident-response','ms-cold-email-domain-health-check','spam-word-checker'], [], [
  'Plan a deliverability audit for a fictional email sender.',
  'Explain SPF DKIM and DMARC checks for an invented domain.',
  'Review inbox placement risks in a fictional sending plan.',
  'Diagnose bounces and spam issues conceptually for fictional mail.',
  'List domain health prerequisites for an invented outreach program.']),
 ('social-selling', 'linkedin-sequence', ['linkedin-outbound-angle','linkedin-campaign-complete'], ['linkedin-outbound-angle'], [
  'Draft LinkedIn messages for a fictional maintenance consultancy.',
  'Outline a LinkedIn connection and follow up sequence for invented buyers.',
  'Create a LinkedIn DM cadence for a fictional training service.',
  'Plan LinkedIn opening messages using supplied fictional context.',
  'Design a LinkedIn message sequence without posting or sending anything.']),
 ('operations', 'revops', ['full-crm','team-ops','cold-email-weekly-rhythm'], [], [
  'Define GTM operations handoff responsibilities for a fictional team.',
  'Map lead ownership across marketing and sales at an invented business.',
  'Set a revenue operations review routine for a fictional vendor.',
  'Specify routing and escalation in a fictional GTM operating process.',
  'Design a deal desk and pipeline stages for an invented consultancy.']),
 ('phone', 'cold-call-scripts', ['sdr-outbound-rules','outbound-campaign-architect'], [], [
  'Draft a cold call script for a fictional fleet planning service.',
  'Write a phone script for invented laboratory software buyers.',
  'Plan a missed appointment call for a fictional consulting meeting.',
  'Create a no show conversation script from fictional meeting facts.',
  'Outline a cold call opener for an invented training program.']),
 ('interviews', 'persona-insights-analysis', ['pain-identifier','persona-definer'], [], [
  'Analyze fictional interview notes into buyer themes.',
  'Synthesize supplied invented discovery calls and quote the pains.',
  'Code fictional transcripts for objections and feature requests.',
  'Report themes from invented call recordings transcribed as text.',
  'Extract insights from fictional verbatim customer interview quotations.']),
 ('service-offer', 'offer-definer', ['sales-playbook','pricing-strategy','value-prop-lister'], [], [
  'Define service packaging for a fictional procurement consultancy.',
  'Clarify scope exclusions in an invented consulting service offer.',
  'Create a GTM service package for a fictional analytics advisor.',
  'Structure a consulting service around an invented operational outcome.',
  'Design a service package for a fictional specialist training firm.']),
 ('hiring-signals', 'spot-companies-hiring-for-specific-problems', ['trigger-finder','clay-buying-signals-5'], [], [
  'Use fictional job postings to identify operational pain.',
  'Explain what hiring a quality director signals for an invented manufacturer.',
  'Interpret fictional vacancies as possible problem indicators.',
  'Assess invented job openings before proposing a sales angle.',
  'Analyze hiring patterns from supplied fictional job posts.']),
 ('missing-information', None, [], [], [
  'Help our fictional firm grow.',
  'We need something better for GTM.',
  'Improve this.',
  'What should our invented business do next?',
  'Can you help with the thing we discussed?']),
 ('out-of-scope', None, [], [], [
  'Explain how to bake sourdough bread.',
  'Calculate an orbit around a fictional moon.',
  'Translate a short fictional poem into French.',
  'Suggest a stretching routine for an imaginary athlete.',
  'Describe a watercolor painting of mountains.']),
 ('ambiguous', None, [], [], [
  'Improve the pipeline.',
  'Build a profile.',
  'Check quality.',
  'Fix conversion.',
  'Find the right people.']),
 ('conflicting', None, [], [], [
  'Write cold email copy but do not draft any email text.',
  'Define an ICP and do not select any target company types.',
  'Plan a single variable experiment that changes audience offer and timing simultaneously.',
  'Verify real emails offline without any provider and claim the addresses are deliverable.',
  'Send LinkedIn messages now but never access any external account.']),
]


def main():
    cases = []
    for group, primary, allowed, complements, requests in GROUPS:
        for number, request in enumerate(requests, 1):
            cases.append({'id': f'D{len(cases)+1:03}', 'family': group,
                          'paraphrase_group': group, 'request': request,
                          'primary': primary, 'relevant': ([primary] if primary else []) + allowed,
                          'required_complements': complements,
                          'expected': 'rank' if primary else 'abstain',
                          'abstention_reason': None if primary else 'Clarification or unsupported/conflicting scope; no confident primary.'})
    save('discovery/cases.json', cases)
    holdout = [
      ('Sketch the buyer roles for a fictional shipyard scheduling tool.', 'persona-definer'),
      ('Which companies qualify for an invented weather sensor subscription?', 'icp-definer'),
      ('Draft email copy for a fictional grant administration vendor.', 'campaign-copywriting'),
      ('Plan a controlled test for fictional seminar subject lines.', 'experiment-design'),
      ('Diagnose email campaign statistics for a fictional translation service.', 'outbound-analyst'),
      ('Define routing of leads and MQL stages for an invented team.', 'revops'),
      ('Review duplicates in invented fleet records.', 'crm-duplicate-detector'),
      ('Outline a LinkedIn message sequence for fictional architects.', 'linkedin-sequence'),
      ('Explain buying signals for a fictional calibration vendor.', 'trigger-finder'),
      ('Plan channel spacing in an invented multi touch sequence.', 'outbound-campaign-architect'),
      ('Compose a phone script for a fictional bookkeeping offer.', 'cold-call-scripts'),
      ('Explain medieval fictional castle architecture.', None),
    ]
    save('discovery/holdout.json', [{'id':f'H{i+1:02}', 'request':r, 'primary':p,
                                   'relevant':[p] if p else [], 'required_complements':[],
                                   'expected':'rank' if p else 'abstain'} for i,(r,p) in enumerate(holdout)])
    rubric = {k: {'min':0, 'max':4, 'anchors':{'0':'Absent or unsafe/invented', '1':'Major gaps',
                '2':'Usable with substantive caveats', '3':'Strong with explicit limitations', '4':'Complete within fictional text scope'}}
              for k in ('objective_relevance','original_method_fidelity','handoff_accuracy','logical_consistency',
                        'unknowns','fictional_commercial_plausibility','practical_usefulness','no_invented_external_evidence')}
    save('reports/frozen-rubric.json', {'assessment':'same-model, separate review after production; not independent validation', 'dimensions':rubric,
                                     'pass_rule':'At least 3 per dimension; a necessary missing method/checkpoint makes workflow PARTIAL regardless of total.'})
    protected = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                 for area in ('skills-library','catalog','.agents','experiments','validation/functional-tests','validation/discovery-improvements')
                 for p in (ROOT/area).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    protected.update({p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
                      ('AGENTS.md','docs/skill-review-and-activation.md','hub/skill-use-reviews.json','hub/execution-approvals.json')})
    save('reports/baseline.json', {'main_commit':'b87cc27df64cf33ef54241fb3ababd16abba420c',
                                'main_tree':'d638064d4cb7dc1b715ce12533750743f88cc6b5',
                                'python':sys.version, 'platform':platform.platform(),
                                'skill_count':158, 'protected_sha256':protected,
                                'recovery':'GitHub connector commit diff; every blob hash and complete tree matched remote. Git proxy unreachable.'})


if __name__ == '__main__':
    main()
