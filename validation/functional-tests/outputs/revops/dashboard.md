# QueuePilot metrics dashboard specification — fictional design

| Metric | Definition | Proposed source / interpretation |
| --- | --- | --- |
| Lead→MQL | MQL cohort / eligible lead cohort | Stage-event log; proposed scoring rule |
| MQL→SQL | Qualified SQLs / matured MQL cohort | Accepted/disposition timestamps |
| SQL→Opportunity | Opportunities / matured SQL cohort | Opportunity creation criteria |
| Speed to lead | First human response − eligible request time, business-hour basis explicit | Response/assignment log; four-hour SLA, staffed demo target five minutes |
| Stage conversion and age | Next-stage entries / cohort; elapsed stage time | Deal-event log, expose incomplete observations |
| Pipeline velocity | Deals × average value × observed win rate / observed cycle days | Matched cohort; $18k/45days are fixture context, not sufficient alone to compute velocity |
| Win rate | Won / terminal won+lost in defined cohort | Exclude open deals; report missing outcomes |
| CAC | Eligible sales+marketing spend / new customers | Spend/outcome records; unavailable now |
| LTV:CAC | Defined customer-value estimate / CAC | Requires retention/margin assumptions; unknown now |
| Coverage | Open qualified pipeline / period quota | Requires quota and stage policy; unknown now |

Three views: marketing—volume, fit/intent, MQL/source mix and cost per MQL; sales—owned pipeline, SLA breaches, stage conversion/age, missed wins and capacity; executive—revenue/target, CAC assumptions, coverage and data-quality gaps. Keep outbound replied/positive/booked/held counts separate and retain sequence/channel/signal attribution.

Targets are proposed operating choices, not externally validated benchmarks. The source's conversion ranges, 3–4x coverage and speed multipliers are not verified for QueuePilot. Track score version, deduplication, suppression, missing timestamps and mature-cohort denominator coverage beside outcomes. No dashboard runtime, external analytics, CRM connector or live result was tested.
