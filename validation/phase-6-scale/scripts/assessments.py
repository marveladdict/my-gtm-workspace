#!/usr/bin/env python3
"""Save Codex's separately authored same-model review judgments, not model calls.

Scores and explanations below were authored after reading all eight strategies
and their upstream artifacts. No automatic score is inferred from structure.
"""
from pathlib import Path
import json

BASE=Path(__file__).resolve().parents[1]
REVIEWS=[
 (1,[4,3,4,3,4,3,3,4],[
  'Canadian expansion objective remains explicit; H1 and H2 are separate learning cells.',
  'Three hypotheses,two cards,three roles,offer ladder and five triggers follow originals. Contact-count quality heuristic and vendor availability remain unverified.',
  'All six dependency edges preserve actual company,role and offer anchors; final synthesis consumes all four outputs.',
  'Annual/setup prices and30-day sandbox are distinguished; sandbox commercial terms still need a decision.',
  'CAD acceptance,French support,residency and ERP compatibility remain explicit unknowns.',
  'Warehouse expansion creates plausible responsibility friction within fiction; actual demand or budget is unproved.',
  'Clear qualification fields and ownership denominator; lacks measured baseline and local-market validation.',
  '12/30 is identified as synthetic; no researched account,contact or customer result invented.']),
 (2,[4,3,4,3,4,3,3,4],[
  'Targets specialist employer acquisition rather than conducting candidate sourcing.',
  'Original ICP/persona/offer/strategic-trigger methods visibly applied; contact feasibility and actual signal detection are unverified.',
  'Milestone and vacancy context flows into persona,rubric offer and timing; all four reach synthesis.',
  'Six-week scope does not guarantee a hire by75 days; full search economics and excluded placement charges remain unresolved.',
  'Agency rules,compensation,candidate availability and future personal-data scope are explicitly open.',
  'Engineering calibration before screening is plausible; a buyer may see GBP12k for specification as too expensive.',
  'Technical acceptance and decision-log metrics are actionable for review; no actual candidate-quality evaluation.',
  'Vacancy and deadline are supplied fiction; no real jobs,profiles or placements claimed.']),
 (3,[4,3,4,4,4,3,3,4],[
  'Consulting acquisition centers on fixed-fee scope decisions in multi-office firms.',
  'Source methods used with complete text deliverables; unmeasured list feasibility and missing proof limit quality confidence.',
  'Fixed-fee company filters become delivery-role pain,approval-matrix offer and office-transition timing.',
  'Register completeness is separated from recovered fees and legal variation rights throughout.',
  'Margin impact,contract rights,sponsorship and current practice remain unknown.',
  'Decision clarity is commercially plausible under assumptions; willingness to pay USD24k is not established.',
  'Qualification,scope and review denominator are usable; no implementation or client-specific contract analysis.',
  '8/20 and40% are strictly synthetic fixture arithmetic,not market evidence.']),
 (4,[4,3,4,3,4,3,3,4],[
  'Industrial targeting,maintenance roles,feasibility offer and engineering timing align with objective.',
  'Four original methods applied; source contact-volume heuristic,vendor features and field feasibility cannot be verified offline.',
  'Second-shift context survives all edges and final strategy; two-line scope is retained.',
  'Study is distinguished from installation and control; how the EUR60k subscription relates to study pricing remains unresolved.',
  'Calibration,certification,safety,causation and workforce review are explicit gaps.',
  'Inspection triage is a plausible hypothesis; unknown hardware feasibility makes the commercial case weakly evidenced.',
  'Provides qualification and reviewer-coverage measures; no performance specification or engineering design.',
  'Four stops never become a causal heat-fault or downtime-saving claim.']),
 (5,[4,3,4,4,4,3,3,4],[
  'Fintech objective stays with nonbank reconciliation review,not payments.',
  'Original targeting,persona,offer and five-card timing methods applied; reach and vendor claims remain unmeasured.',
  'Entity expansion and treasury-role constraints are preserved across all dependency edges.',
  'Three-entity simulation is explicitly distinguished from fourth-entity trigger and production readiness.',
  'Security,retention,compatibility,authority and actual close duration stay unknown.',
  'Reviewer ownership is plausible; USD72k procurement and integration value remain unvalidated.',
  'Concrete intake and review denominator support a process conversation,not deployment.',
  '18 unmatched entries remain fictional with no invented financial materiality or close result.']),
 (6,[4,3,4,4,4,3,3,4],[
  'Healthcare administration objective is served without drifting into clinical claims.',
  'All four original text methods applied; contact feasibility and service availability remain outside evidence.',
  'Site expansion,administrative role and synthetic-token scope transfer accurately into timing and synthesis.',
  'Privacy gate,token scope and clinical exclusions remain consistent across artifacts.',
  'Privacy agreement,EHR compatibility,clinical escalation,adoption and delay are all explicit unknowns.',
  'Routing ownership is plausible under fiction; actual procurement and adoption could invalidate it.',
  'Provides a four-week review and hold conditions; lacks user testing and system feasibility evidence.',
  '9/25 tokens do not become patient delays or a healthcare outcome.']),
 (7,[4,3,4,4,4,3,3,4],[
  'Security-services acquisition centers on questionnaire governance,not certification.',
  'Original methods and five trigger cards followed; list feasibility and vendor mappings unverified.',
  'First enterprise review,security champion and evidence-ownership offer survive every handoff.',
  'Eight-week offer explicitly rejects a ten-day deadline fit; absent CISO is recognized.',
  'Controls,legal representations,SLA,permissions and urgency are kept unknown.',
  'Governance advisory is plausible; USD40k value and actual buyer urgency are untested.',
  'Support/hold/rewrite states and scope gates are practical; no real assurance evaluation.',
  '14 expired synthetic links never become claims about real security posture or lost business.']),
 (8,[4,3,4,4,4,3,3,4],[
  'Training acquisition targets first-time manufacturing supervisors through organizational buyers.',
  'Original targeting,role,offer and strategic-timing methods used; contact count and vendor feature state unverified.',
  'Promotion cohort,L&D pain,twelve-seat offer and release-time constraint are preserved through synthesis.',
  'Ten supplied promotions fit12 seats;14-person hypothesis requires explicit participant/capacity choice.',
  'Release time,language access,instructors,baseline competence and workplace transfer stay unknown.',
  'Practice-based handover learning is plausible; price and workplace relevance require validation.',
  'Clear rubric/participation plan and scheduling gate; no curriculum delivery or transfer study.',
  'Synthetic omissions do not become safety claims; no training outcomes fabricated.']),
]


if __name__=='__main__':
    rubric=json.loads((BASE/'reports/frozen-rubric.json').read_text());keys=list(rubric['dimensions']);rows=[]
    for n,scores,reasons in REVIEWS:
        value={'run':f'run-{n}','assessment_kind':'same-model assessment, separate review after production; not independent validation',
               'status':'PASS' if min(scores)>=3 else 'PARTIAL','scope':'Completeness/usefulness of fictional text strategy only; no proven market effectiveness.',
               'scores':{k:{'score':s,'explanation':r} for k,s,r in zip(keys,scores,reasons)},'total':sum(scores),'maximum':32,
               'reviewer_limit':'Same Codex producer/evaluator; shared assumptions and blind spots. Four common methods across eight industries are narrow method coverage.'}
        (BASE/f'applications/run-{n}/evaluation.json').write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n');rows.append(value)
    (BASE/'reports/quality-assessments.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
