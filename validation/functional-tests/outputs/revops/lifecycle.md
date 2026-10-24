# QueuePilot lifecycle specification — fictional design

Scope: $18k sales-led SaaS, 45-day cycle, 200 monthly leads. Current spreadsheet remains the fixture system of record until a CRM is selected; preserve one contact/account ID, source, owner, stage and event timestamps. All SLAs below are proposed, not measured service levels.

| Stage | Entry | Exit | Accountable owner |
| --- | --- | --- | --- |
| Subscriber | Explicit content opt-in | Identified company/basic contact supplied | Marketing |
| Lead | Contact/account identity recorded | Fit and engagement evaluated or disqualified | Marketing |
| MQL | Fit>=50, engagement>=10, total>=65, no suppression | Sales qualifies or rejects with reason | Marketing until sales acceptance |
| SQL | Sales accepts and qualifies in conversation | Opportunity criteria met or recycled | Assigned seller |
| Opportunity | Budget, authority, need and timeline established | Won or lost decision | Seller |
| Customer | Signed agreement and documented handoff | Renewal/expansion/churn process | Customer success owner |
| Evangelist | Actual reference/referral consent and suitable relationship | Ongoing consent-based participation | Customer success + marketing |

Handoff: assign immediately in a later implementation; seller first contact within four business hours, qualify/reject within 48 hours. Proposed demo-request fast response target: five business minutes if staffed; no conversion multiplier promised. Escalate overdue work to founder; log who accepted and when. Rejection reasons include no fit, insufficient intent, timing, duplicate and suppression; recycle only where appropriate, never an opted-out lead into more outreach.

Outbound contacts have a separate path: targeted → in sequence → replied → positive → meeting booked → meeting held → opportunity. Record signal, tier, sequence, channel, owner and timestamps. Neither cold targeting nor a reply automatically creates an MQL or opportunity. Distinguish booking from held meetings and positive interest from signed revenue.

Definitions require agreement among marketing, sales and CS before automation. No reference consent, stage changes or handoffs actually occurred in this fictional design.
