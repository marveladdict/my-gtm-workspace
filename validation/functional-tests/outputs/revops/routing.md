# QueuePilot routing rules — fictional design

Order: suppression/duplicate eligibility gate → named-account owner → territory → suitable available capacity → founder fallback. Preserve named-account ownership when using temporary coverage; route the response task to fallback rather than silently changing strategic ownership. No unassigned lead may advance while owner is unresolved.

Fixture rules: HelioDesk named owner Kim; US territory Jo; Canada Kim; founder coverage fallback. Check PTO, capacity, language/complexity and existing customer/account ownership before a new assignment. Round-robin only within an eligible available pool; never bypass a named owner just to equalize counts. If founder also unavailable, hold with explicit unresolved reason and escalate; do not invent availability.

| Supplied case | Decision | Reason / audit entry |
| --- | --- | --- |
| L1 HelioDesk US | Kim retains account; founder coverage task proposed | Named match outranks US; Kim at capacity |
| L2 other US | Founder coverage proposed | Jo on PTO; territory unavailable |
| L3 Canada | Founder coverage proposed | Kim at capacity |
| L4 opted out | No outreach route | Suppression overrides scoring and ownership |

Every decision log should retain contact/account ID, event time, rule version, score snapshot, candidate owner, capacity/PTO reason, final task owner, suppression state and SLA clock. Escalate missed four-business-hour first-contact SLA and 48-hour disposition SLA. Founder availability is a required implementation check, not an observed fact in this test.

Special form-submit enrichment, booking branches and late-result behavior depend on the missing inbound-routing playbook; not designed or claimed here. No actual routing or notification occurred.
