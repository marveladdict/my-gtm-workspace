# QueuePilot pipeline configuration — fictional design

| Stage | Required fields | Exit gate |
| --- | --- | --- |
| Qualified | Contact/account, source, fit/intent, owner | Discovery scheduled |
| Discovery | Pain, current process, timing | Need confirmed and evaluation scheduled |
| Demo/Evaluation | Requirements, decision roles, security needs, agreed success criteria | Positive evaluation and requested proposal |
| Proposal | Price, terms, stakeholders, proposal date | Proposal reviewed with buying group |
| Negotiation | Redlines, approval chain, expected close and reason | Agreed terms and contract sent |
| Closed Won | Signed contract, payment terms, CS owner | Documented CS handoff |
| Closed Lost | Loss reason, alternatives if actually known | Logged review; no invented competitor |

No skipped-stage advance without recorded reason; do not invent budget/authority to meet a field gate. Require a reason for close-date movement. Stale-stage rule: flag age above twice the observed stage average once enough history exists; no current average supplied. For now expose age rather than fabricate a threshold.

Proposed automation only: create assigned handoff task; alert on SLA breach; notify owner on meeting booking; flag stale/skip events; create CS handoff task on actual closed-won. Do not automatically send proposals or messages without reviewed action scope. Deduplicate by durable account/contact IDs with domain/name review; ambiguous collisions require human review rather than destructive merging.

Standard $18k pricing follows documented business policy only; no discount authority inferred. Nonstandard terms, multi-year or exceptional discounts need named manager/finance/legal approvals before agreement. Platform-specific recipes are absent and no CRM has been selected; this document is configuration intent, not implemented automation.
