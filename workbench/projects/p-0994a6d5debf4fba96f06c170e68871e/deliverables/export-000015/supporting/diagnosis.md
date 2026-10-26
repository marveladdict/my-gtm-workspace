# QueueFern — fictional outbound diagnosis

Original method: `skills-library/measurement-testing/outbound-analyst/SKILL.md`. This is a full audit of supplied synthetic counts. Channel is treated as email [ASSUMPTION] because the brief gives delivered emails; lead counts, repeat touches, sequence length, reply classifications, warmup and complaint logs are unknown. Attempted counts may be messages rather than unique contacted leads, so the source's lead-based benchmarks are only directional comparisons.

## Delivery first

Delivery: prior 950/1,000 = 95%; current 900/1,000 = 90%.
Verdict: warning — the reported delivery share fell 5 percentage points.
Benchmark: the original recommends reviewing warmup health before copy; its warmup-90+ heuristic is an unverified source recommendation, not a measured inbox property.
Likely cause: list quality or infrastructure are hypotheses. The undelivered 5%/10% cannot be called bounce rates without reason codes.
Fix: before any authorized future send, inspect failure categories, suppression rules and actual infrastructure logs. No mailbox or service was queried here.

## Replies

Overall reply rate per attempted message: prior 30/1,000 = 3.0%; current 18/1,000 = 1.8%.
Verdict: below the original's 2% email-only lower boundary on this chosen denominator; the decline is descriptive, not causal.
Benchmark: source email-only table calls roughly 2–4% average; its separate global 501–1,000-lead cohort is 1.9%. These are different populations. Neither is an independently verified target for this fictional campaign.
Likely cause: targeting, message relevance and reduced delivery all merit review. Both segment and copy changed, so none is identified as the cause.
Fix: retain the prior and current versions; restore a stable audience definition before testing one copy element. Examine reply reasons when safely supplied.

Delivered denominator cross-check: prior 30/950 = 3.158%; current 18/900 = 2.000%. The current verdict crosses the source's boundary merely by changing denominator; report both and keep one predefined metric for decisions.

## Positive replies and meetings

Positive reply rate per attempted message: prior 5/1,000 = 0.5%; current 3/1,000 = 0.3%.
Verdict: within the source's quoted 0.1–0.5% range, below its 1–5% “good” heuristic; too few positive events to infer a reliable change.
Benchmark: original PRR table, cited as an unverified reference. Its heading conflates PRR and meetings, but its note correctly separates them; this audit keeps them distinct.
Likely cause: offer fit, CTA friction or targeting could matter; no classified reply text is supplied.
Fix: define a positive reply rubric and inspect qualified-interest reasons before changing the offer.

Meetings per attempted message: prior 2/1,000 = 0.2%; current 1/1,000 = 0.1%.
Meetings per reply: prior 2/30 = 6.667%; current 1/18 = 5.556%.
Verdict: a useful handoff diagnostic with very small counts, not proof of deteriorating sales execution.
Fix: review qualification criteria and CTA clarity; do not equate the three current positive replies with three booked meetings.

## Lower-priority signals and decision

Open, click, LinkedIn acceptance, call, spam and unsubscribe metrics are unavailable. Do not invent them or add tracking merely to fill a table. No causal estimate, confidence interval, real deliverability proof or guaranteed fix follows from these cohorts.

Handoff decision: Current replies are 18/1,000 attempted (1.8%); delivery is 900/1,000 (90%); changing segment and copy together prevents causal attribution.

Priority: investigate the delivery gap first, then freeze targeting/offer/infrastructure and evaluate a single opener variable. Launch remains blocked because there are no real leads, accounts, verified infrastructure or approved external operations.
