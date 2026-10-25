# SableDock closed-loop readback

FICTIONAL. Uses the actual RevOps output: **fit plus engagement requires a holdout before promotion**. Verdict:**unproven;do not promote**. The new paper design is unshipped;supplied aggregate cohorts describe a fictional earlier trial,not verified results of this exact rule.

## Change,owner and data status

Change tested in fiction:fit-plus-engagement routing instead of download-only qualification. Proposed design owner:Operations Lead. Baseline window:August1–31,2026. Candidate:September1–30,2026. Source systems pulled:none. Inputs are frozen synthetic CRM/manual-review summaries,not platform analytics or a successful connector pull. Owner feedback,attribution completeness and decision-time won/lost rows are absent. No current-code,prompt,skill or CRM patch was promoted.

## Baseline versus candidate

| Metric | Baseline | Candidate | Delta and interpretation |
| --- | ---: | ---: | --- |
| SQL/MQL precision proxy | 12/40=30% | 12/30=40% | +10percentage points;not won-deal precision |
| SQL/eligible | 12/100=12% | 12/100=12% | No improvement in qualified volume |
| MQL review workload | 40 | 30 | -25%,but corrections worsen |
| Reported missed wins | 3 | 4 | +1;true-win denominator unavailable |
| Human correction rate | 10% | 20% | Doubled,adverse |
| Runtime | 1.0seconds | 1.4seconds | +40%,adverse |
| Cost | 10synthetic units | 14synthetic units | +40%;not actual spend |

Primary metric winner:candidate on SQL/MQL only. Secondary outcome volume is tied;downside is worse. Recall,false-positive win labels,and revenue effect cannot be calculated from these aggregates. Do not infer wins from SQLs or use an unknown denominator.

## Judgment and caveats

The source's promotion rule requires a primary benefit or repeatable signal with acceptable downside. The candidate fails the downside condition and lacks exact rule identity,observed outcomes and comparable windows. August/September seasonality,cohort mix and manual-label changes are plausible confounders,not proven explanations. No statement that this is a completed live closed loop is warranted.

## Candidate patch and next readback

Propose a written rule-version/eligibility contract,not a change to an imported skill. Add decision-time feature timestamps,reason-coded corrections,capacity and suppression checks,and later won/lost labels. Freeze the next candidate before a new holdout;retain the prior fictional baseline until review. A real trial requires separate operational authorization and rollback ownership.

Next proposed readback:November25,2026,conditional on an authorized cohort with sufficient follow-up. Report SQL/eligible and won-outcome precision/recall,missed wins,review workload,corrections,cost/runtime and attribution status. Decide keep testing,rollback or promote only from actual comparable evidence. Better-looking precision alone does not justify adoption.

Handoff anchor: precision improves but downside and provenance prevent promotion
