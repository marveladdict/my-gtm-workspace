# AuditSprout — conditional measurement and experiment plan

Original: `skills-library/optimization/experiment-design/SKILL.md`.
Actual input is the three campaign angles, including: Start discovery with the ownership angle; keep segment fixed for any later opener-only comparison, and leave performance unverified.

Status: PARTIAL. The original requires a healthy baseline and says not to experiment before a single shipped campaign has run for three weeks. This fictional launch has no sends, baseline, leads or infrastructure evidence. Authorization to interpret the method does not supply those missing inputs. No experiment is ready to launch.

## First establish a measurable baseline

Before any separately authorized future campaign, confirm the ICP and champion assumptions in problem conversations. Use the ownership angle as a hypothesis, with no “we noticed your audit” claim unless an actual signal is confirmed.

An authorized campaign owner would record eligible contacts/accounts, actual sent-message events, delivered/failure counts, reply classifications, positive replies and qualified meetings separately. Define the denominator before use and retain a deduplication rule. Do not equate meetings with positive replies. Owner-and-due-date request coverage is a separate product-use measure, not an outreach conversion result.

The original baseline gate is ≥1% overall reply after 200+ sends; a single baseline sequence must complete three weeks. These are source heuristics, not a guarantee of healthy infrastructure. Missing complaint, failure-code or delivery evidence also blocks launch readiness. No email audit or provider is invoked.

## Conditional one-variable design

Hypothesis: “An ownership-tension opener will produce more positive replies than a neutral review-queue opener within the same first-audit security-lead cohort.” This is an untested assumption.
Type: copy-only; variable: first sentence.
Proposed control: “Your team may be organizing an evidence-review queue for its first audit.”
Proposed variant: “Your first audit review gets harder when evidence requests still lack a clear owner.”
Control copy is provisional; no historical control exists.

Constants: US 60–100-person B2B SaaS, first-audit eligibility, security-lead role, account assignment, offer, subject, remaining body, CTA, infrastructure, send window, sequence length and timing. Randomize accounts with one eligible contact/account; do not let accounts cross arms. Changing audience and opener together would be combined hypothesis generation, not a copy result.

## Sample, criteria and timing — unresolved gates

Use the original 2,000/arm default as a provisional placeholder only. Its table ranges from roughly 500/arm for 1%→2% to 10,000/arm for 1%→1.2%; the baseline/effect needed to select a design are UNKNOWN. Obtain a design review once a real baseline and practical minimum effect exist.

Predeclare success, failure and inconclusive regions after baseline collection, before any test launch. A candidate adoption rule would require sufficient sample, a complete day-21 window, stable delivery and a prespecified interval excluding no effect, alongside practical uplift. Until thresholds are set, the success criterion is NOT READY. No p-value, winner or confidence is invented.

If a future test is authorized, start both arms together and keep their schedules identical. Measure only after all contacts complete the full sequence and day-21 window. Original follow-ups, upload tools and positive-reply-scoring commands remain outside this offline task. A measurement date cannot be committed without a valid start date.

## Confidence-weighted reporting and decisions

Results remain null. HIGH confidence would require the single variable, adequate sample, stable denominators and complete measurement window. A ≥20% high-confidence lift could be considered for a new baseline; 10–20% requires fresh-lead replication; <10% is inconclusive; combined-test gains need isolated follow-ups. If variant bounce rate doubles control, disqualify the test, using actual bounce reason codes rather than undelivered share.

The angle method's 50-send screening rule is not a replacement for these gates. There is no screening result either. Record hypotheses and losses; never describe a planned test as executed.

The accompanying `experiment.yaml` preserves the proposed design and all unknown result fields. Its file lives in this isolated project rather than the original skill's suggested home-directory path. Incomplete requirements: shipped baseline, quantified effect/thresholds, actual sample, verified infrastructure and a valid launch/measurement date. Live launch and results are blocked.

Handoff decision: Use a baseline-first measurement plan; keep experiment results and dates unknown until the original readiness gates are met.
