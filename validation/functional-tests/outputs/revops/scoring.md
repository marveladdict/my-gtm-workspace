# QueuePilot scoring specification — fictional design and arithmetic

Fit components from supplied fixture: role25, size20, industry15, US/Canada geography10, compatible export10; max80. Engagement: demo20, pricing10, content5, none0; max20, use strongest verified event rather than stacking unlimited visits. Suppression/opt-out blocks routing regardless of score; competitor or clearly irrelevant role is a disqualification requiring review. Missing attributes score zero, not inferred match.

Proposed MQL rule [ASSUMPTION]: fit>=50 AND engagement>=10 AND total>=65 AND no suppression. Threshold65 retains both development wins while avoiding treating perfect fit alone or content engagement alone as intent. No outcome feature is used in scoring.

| Development row | Fit + engagement | Decision | Supplied terminal test label |
| --- | ---: | --- | --- |
| D1 | 80+20=100 | MQL | Won |
| D2 | 65+5=70 | Not MQL: intent gate | Not won |
| D3 | 80+0=80 | Not MQL: intent gate | Not won |
| D4 | 55+10=65 | MQL | Won |

Illustrative later cohort, same rule without retuning:

| Row | Fit + intent | Baseline any engagement>=5 | Proposed | Label |
| --- | ---: | --- | --- | --- |
| H1 | 80+20=100 | Route | Route | Won |
| H2 | 65+5=70 | Route | Hold | Not won |
| H3 | 80+0=80 | Hold | Hold | Won |
| H4 | 70+10=80 | Route | Route | Not won |
| H5 | 55+10=65 | Route | Route | Won |
| H6 | 50+5=55 | Route | Hold | Not won |

Treat fixture booleans as terminal test labels solely for this arithmetic; real evaluation requires dated fully observed won/lost cohorts and excludes open deals. Baseline TP2/FP3/FN1: precision2/5=40%, recall2/3=66.7%, five routed. Proposed TP2/FP1/FN1: precision2/3=66.7%, recall2/3=66.7%, three routed. Missed win H3 remains; workload reduces5→3 (40%) in this tiny fixture, not a business forecast.

All rows were visible to the model; this is not blinded holdout validation. Aggregate supplied fit points were not reconstructed from absent attributes. Before production use, freeze the rule on development data; test on a later untouched mature cohort with only qualification-time features; report calibration, precision, recall, missed wins, false positives and capacity impact. Pilot under monitoring with rollback; do not tune on the holdout or claim these six rows validate predictive performance.
