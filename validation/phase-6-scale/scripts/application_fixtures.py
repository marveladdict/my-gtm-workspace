#!/usr/bin/env python3
"""Freeze eight authored fictional briefs/designs; this cannot authorize skills."""
from freeze import save


BUSINESSES = [
 ('run-1','QuayLedger','SaaS new-market entry',
  'A subscription tool assigning an owner and reconciliation checklist to inventory exceptions; expand from a fictional home market into Canada.',
  'CAD 18,000 per year; optional CAD 2,000 guided setup.',
  'Canadian specialty wholesalers, 80–300 employees, 2–5 warehouses; exclude consumer retailers and single-site firms.',
  'Inventory Control Director','COO','Warehouse Systems Manager',
  'Read-only exception import, named ownership, daily aging view; no ERP replacement.',
  '30-day sandbox using synthetic inventory exceptions; no ERP connection.',
  ['A fictional regional expansion creates a third warehouse.','A synthetic weekly exception queue has 30 items, 12 with no owner.'],
  ['CAD pricing acceptance','French-language support needs','Canadian data residency requirements','ERP compatibility']),
 ('run-2','ForgeSpan Search','Specialist recruitment services',
  'A recruitment service assessing industrial controls engineers against an employer-approved commissioning rubric.',
  'GBP 12,000 fixed six-week search; compensation and placement charges excluded.',
  'UK industrial integrators, 60–220 employees, commissioning a new production line within 90 days; exclude temporary general labour.',
  'Engineering Director','Managing Director','Talent Acquisition Lead',
  'Role calibration, anonymized synthetic assessment rubric and weekly shortlist decision log; no candidate sourcing in this exercise.',
  'One-role six-week search specification using fictional candidate profiles only.',
  ['A fictional integrator has an unfilled controls role for 40 days.','A synthetic commissioning schedule has a milestone in 75 days.'],
  ['Employer agency policy','Candidate availability','Compensation band','Permission for future real candidate handling']),
 ('run-3','MarginWeave Advisory','B2B consulting',
  'A consulting service mapping scope-change decisions for engineering consultancies to reduce unpriced work.',
  'USD 24,000 for a six-week diagnostic and decision-process specification.',
  'US engineering consultancies, 40–150 employees, 10–30 concurrent fixed-fee projects; exclude sole practitioners and public tenders.',
  'Delivery Director','Managing Partner','Finance Director',
  'Scope-change register, approval matrix and project review playbook; no legal or accounting advice.',
  'Six-week process design with one synthetic project cohort.',
  ['A fictional practice added a second delivery office.','A synthetic project review shows eight unpriced scope changes out of twenty.'],
  ['True margin impact','Contract variation rights','Partner sponsorship','Current approval practices']),
 ('run-4','ThermaRail Instruments','Industrial technology',
  'A condition-monitoring kit flagging abnormal heat patterns on packaging lines for technician review.',
  'EUR 60,000 annual subscription for two lines; installation and safety engineering separate.',
  'German packaging manufacturers, 150–600 employees, two or more automated lines; exclude hazardous process control and medical devices.',
  'Maintenance Director','Plant Manager','Automation Engineer',
  'Synthetic sensor trend review, threshold annotations and inspection queue; advisory only, no automated shutdown.',
  'Two-line offline feasibility study using synthetic temperature traces.',
  ['A fictional plant adds a second packaging shift.','A synthetic log has four unplanned inspection stops in one month.'],
  ['Sensor calibration','Hardware certification','Safety review','Downtime causes','Works council requirements']),
 ('run-5','ClearTrellis Treasury','Fintech software',
  'Software organizing treasury reconciliation exceptions and recording reviewer sign-off for nonbank business finance teams.',
  'USD 72,000 per year, with no funds movement or custody.',
  'US B2B subscription companies, 250–900 employees, three or more legal entities; exclude banks and consumer lending.',
  'Treasury Director','CFO','Controller',
  'Read-only synthetic ledger reconciliation, exception aging and approval evidence; no financial advice or payment initiation.',
  'Six-week synthetic close simulation across three invented entities.',
  ['A fictional group creates a fourth legal entity.','A synthetic month-end fixture has 18 unmatched entries.'],
  ['Security diligence','Accounting system compatibility','Record retention','Budget authority','Actual close duration']),
 ('run-6','ClinicHarbor Admin','Healthcare administration software',
  'Administrative software tracking referral-routing ownership without clinical decision-making.',
  'USD 30,000 annual subscription for one administrative team.',
  'US outpatient provider groups, 100–400 staff, 3–8 sites; exclude inpatient clinical systems and single-practitioner offices.',
  'Referral Operations Director','COO','Privacy Officer',
  'Synthetic referral status queue, owner assignment and aging summary; no patient data or treatment recommendations.',
  'Four-week sandbox with invented administrative tokens and no patient attributes.',
  ['A fictional group opens a fourth site.','A synthetic referral queue has 25 tokens, 9 lacking an owner.'],
  ['Privacy agreement requirements','EHR compatibility','Clinical escalation boundaries','Staff adoption','Actual queue delay']),
 ('run-7','BastionFern Security','B2B cybersecurity services',
  'A service designing evidence ownership for vendor-security questionnaire responses.',
  'USD 40,000 eight-week advisory engagement; no penetration testing.',
  'US B2B SaaS firms, 100–350 employees, entering enterprise procurement; exclude incident response and government classified work.',
  'Security Director','CISO','Sales Engineering Director',
  'Questionnaire evidence index, reviewer responsibilities and expiry policy; no certification, audit opinion or security guarantee.',
  'Eight-week tabletop using entirely fictional questionnaires.',
  ['A fictional software firm enters its first enterprise procurement review.','A synthetic questionnaire has 14 answers with expired evidence links.'],
  ['Actual control maturity','Legal representations','Buyer response SLA','Evidence permissions','Procurement urgency']),
 ('run-8','CraftOrbit Academy','Professional training',
  'A cohort workshop teaching first-time manufacturing supervisors structured shift handovers.',
  'EUR 15,000 for a six-week cohort of twelve; no accredited certification.',
  'Irish manufacturers, 120–450 employees, 8–20 first-time shift supervisors; exclude individual consumer courses.',
  'Learning and Development Director','Operations Director','Shift Manager',
  'Fictional shift scenarios, role practice and an observation rubric; no claim of improved safety or productivity.',
  'Six-week twelve-person cohort design using synthetic shift logs.',
  ['A fictional factory promotes ten supervisors into new roles.','A synthetic handover exercise has six missing escalation owners.'],
  ['Shift release time','Language accessibility','Instructor capacity','Baseline competence','Observed workplace transfer']),
]


def main():
    index=[]
    for run,name,sector,product,pricing,constraints,champion,buyer,influencer,features,pilot,facts,unknowns in BUSINESSES:
        objective=f'Develop a fictional GTM strategy for {name}: define ICP, buyer personas, outcome-led service packaging and buying signals.'
        brief={'fictional':True,'label':'All companies, people, inputs and observations are fictional; no external evidence.',
               'company':name,'business_type':sector,'objective':objective,'product':product,'pricing':pricing,
               'constraints':constraints,'role_hypotheses':{'champion':champion,'economic_buyer':buyer,'influencer':influencer},
               'features':features,'pilot_scope':pilot,'synthetic_facts':[{'id':f'F{i+1}','text':v,'status':'FICTIONAL_SUPPLIED'} for i,v in enumerate(facts)],
               'existing_customers':[],'proof':'Unknown: no real customers, results, testimonials, contact counts or market research.',
               'current_triggers':[],'unknowns':unknowns,
               'operating_scope':'Drafts and fictional reasoning only. No imported code, external services, account access, outreach or real personal data.',
               'approval_scope':'Phase 6 user request authorizes new reviewed fictional text applications; no stakeholder approval of future commercial actions.'}
        design={'queries':[f'Define ICP and account fit for fictional {name}.',f'Define buyer personas for fictional {name}.',
                           f'Define an outcome-led service package for fictional {name}.',f'Prioritize buying signals for fictional {name}.'],
                'steps':[
                 {'id':'icp','skill':'icp-definer','depends_on':[],'requires':['product','pricing','constraints'],'reason':'Compare narrow company hypotheses before selecting roles.'},
                 {'id':'persona','skill':'persona-definer','depends_on':['icp'],'requires':['product','pricing'],'reason':'Map selected company problems to specific buyer roles and approval chains.'},
                 {'id':'offer','skill':'offer-definer','depends_on':['icp','persona'],'requires':['features','proof'],'reason':'Translate the selected audience and personal pain into bounded outcome-led packaging.'},
                 {'id':'triggers','skill':'trigger-finder','depends_on':['icp','persona','offer'],'requires':['current_triggers'],'reason':'Prioritize event-based timing against the actual selected audience, role and offer.'}]}
        # Empty trigger history is meaningful supplied information, not missing.
        brief['current_triggers']='None in use; strategic mode requested, not detection or setup.'
        save(f'applications/{run}/brief.json',brief);save(f'applications/{run}/design.json',design)
        index.append({'run':run,'company':name,'business_type':sector,'objective':objective})
    save('applications/index.json',index)


if __name__=='__main__':main()
