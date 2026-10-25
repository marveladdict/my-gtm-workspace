# SableDock RevOps design

FICTIONAL sales-led software,USD30,000ACV,60-day sales cycle,200leads/month,generic CRM of record and manual marketing queue. Current MQL=any whitepaper download;no SLA. Context-file check found no product-marketing file. This is a paper specification,no CRM implementation or account access. Source speed/benchmark claims are unverified;the required documents below use explicit proposed rules instead.

## Five standalone specifications

1. `lifecycle.md`:fit and engagement are both necessary;distinguish inbound lifecycle from outbound response stages. Proposed4-business-hour contact/48-hour acceptance SLA is a review target,not observed performance.
2. `scoring.md`:fit60/engagement40,threshold60 with minimumfit40 and engagement15;unknowns held,unsubscribes suppressed. No outcome-trained or validated predictive model claimed.
3. `routing.md`:named-account ownership first,territory next,capacity-aware rotation last;fallback queue with accountable manager. Decisions need audit records.
4. `pipeline.md`:stage fields and exit evidence,stale/skip alerts,term-approval gates;no automatic proposals or external writes.
5. `dashboard.md`:marketing/sales/executive views with exact denominators,unknown cost/LTV explicitly absent.

## Scoring and evidence limit

The brief supplies synthetic aggregate trials,but no eligible won/lost feature rows at decision time. Therefore do not claim to train or validate the new score. Freeze the proposed rule,define a later outcome-observed holdout,and report precision,recall,missed wins,false positives and review workload before promotion. Missing labels make recall unknown. The downstream readback should compare supplied trial counts and reject promotion if downside worsens or trial identity differs from this design.

## Implementation boundary and ownership

Operations Lead owns the draft rule and rollback decision;Marketing/Sales/CS must review definitions before any live pilot. GenericCRM remains canonical;duplicate matches go to human review,never silent merges. Unassigned leads escalate to the Sales Manager;unknown fit does not become a low score or automatic rejection. Changes require a frozen version,owner,date and rollback pointer.

No form-submit enrichment,booking integration or external routing branch is selected;the original's additional inbound-routing reference is therefore outside this scope. Optional reference templates are absent and not claimed read. ProposedSLA,score and dashboards are specification outputs,not deployed operations or observed commercial improvements.

Handoff anchor: fit plus engagement requires a holdout before promotion
