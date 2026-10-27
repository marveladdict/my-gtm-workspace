# PHASE 7.6 — GTM Workbench Usability and Workflow Simplification

## Role

Act as a Principal Software Engineer, GTM Engineer, Workflow Architect, Python CLI/UX Specialist, and Software Quality Assurance Engineer.

**Repository:** `marveladdict/my-gtm-workspace`

**Base branch:** Latest `main`, including merged PR #11.

**New working branch:** `phase-7-6-workbench-usability`

## Primary objective

Improve the existing offline GTM Workbench so that a beginner can use it with Codex's assistance without navigating dozens of commands, manually assembling complicated workflows, or losing track of approvals and checkpoints.

This is targeted engineering and usability remediation, **not another major architectural rebuild**.

Phase 7.5 successfully validated a new fictional SignalHarbor project, but identified several usability problems.

Use the actual Phase 7.5 findings as the basis for implementation.

Do not invent features that are not supported by the existing architecture.

### Current verified starting point

The project includes:

- 158 imported GTM skills.
- A functioning Python standard-library Workbench.
- Skill discovery and multi-skill orchestration.
- Per-run, hash-bound authorization.
- Immutable evidence and project revisions.
- Resumable projects.
- Phase 7.5's SignalHarbor demonstration.
- 211 automated tests in the previous validation.

Before making changes, confirm these facts against latest `main`.

Read:

- `AGENTS.md`
- `docs/workbench-first-run.md`
- `hub/workbench.py`
- `scripts/workbench.py`
- `hub/discovery.py`
- `hub/engine.py`
- `hub/multi_skill.py`
- `hub/skill_use.py`
- `validation/phase-7-5-hands-on/usability-assessment.md`
- `validation/phase-7-5-hands-on/proposed-fixes.md`
- Relevant historical integrity and permission checks.

Record the exact base commit.

Preserve all original imported skills and previous evidence.

---

## A. Make skill discovery easier

Phase 7.5 required ten discovery calls, including exact-name searches to find an important copy-screening companion.

Improve the existing retrieval process so users can naturally request tasks such as:

- Check my cold email for spam words.
- Review outreach copy for risky wording.
- Screen email drafts before sending.
- Find buyer personas and then write personalized messages.
- Develop an ICP and prepare suitable outbound content.

### Requirements

1. Extend the existing discovery engine rather than create a competing skill selector.
2. Improve recognition of task-specific quality assurance methods, including `spam-word-checker`.
3. Recognize complementary methods when genuinely required.
4. Distinguish creative writing from QA/review tasks.
5. Retain clear selection explanations.
6. Avoid returning unrelated infrastructure methods for copy-screening requests.
7. Do not assume that discovering a skill authorizes using it.

### Testing

Create at least 40 new, frozen natural-language discovery cases across multiple categories.

Include positive, negative, ambiguous, and related-task cases.

Evaluate existing behavior before changes.

After implementing the fix, run all previous Phase 4.5, 6, and 6.1 discovery regressions.

Record:

- Top-one accuracy.
- Top-five recall.
- Required companion recall.
- Irrelevant recommendations.
- Clarification behavior.
- Regressions.

Do not alter frozen expected outcomes to make the new results look better.

Do not claim universal semantic accuracy from a bounded rule-based engine.

---

## B. Make project status and checkpoint visibility clear

The Phase 7.5 Workbench could resume projects, but it could not clearly tell the user which original-method approval or confirmation was pending.

Implement a **checkpoint visibility mechanism** using existing project state and immutable records.

Support a status such as:

"Awaiting your confirmation: Campaign Copywriting — subject line and opening sentence."

### Requirements

- Expose the currently pending checkpoint.
- Show what decision is needed next.
- Distinguish method-specific confirmations from run authorization.
- Retain exact owner response evidence.
- Prevent a response for one checkpoint from approving another.
- Do not auto-approve, infer consent, or skip original mandatory gates.
- Avoid silently overwriting past checkpoint evidence.
- Preserve compatibility with existing saved projects.

A user should be able to resume a project and immediately know what decision is outstanding.

If historical projects lack checkpoint metadata, display an honest "not recorded" or "unknown" state rather than inventing progress.

---

## C. Distinguish workflow readiness from evidence completeness

Currently, a project can be `READY_FOR_CODEX` while important commercial or method-specific evidence remains unknown.

Improve the user-facing status output to distinguish:

1. **Software readiness:** Can the next authorized Workbench operation proceed?
2. **Method readiness:** Are the original skill's required inputs and checkpoints satisfied?
3. **Evidence readiness:** Are customer proof, campaign baselines, contact populations, and other requested evidence available?
4. **Commercial readiness:** Has any market or campaign effectiveness actually been validated?

For example:

- Workflow: READY_FOR_CODEX.
- Customer proof: UNKNOWN.
- Campaign baseline: MISSING.
- External integrations: NOT EXECUTED.
- Commercial effectiveness: UNVERIFIED.

These statuses must not falsely imply that a campaign is ready for real-world deployment.

Do not infer missing evidence merely from generic business text.

Do not introduce arbitrary semantic validation masquerading as factual verification.

---

## D. Reduce unnecessary commands

The Phase 7.5 operator used **59 actual Workbench CLI calls**, including six deliberate rejection checks.

Some commands were necessary to preserve state, authorization, and evidence.

Others were repeated because the interface was too cumbersome.

Identify opportunities to combine safe, related read-only steps.

Consider:

- A single project overview command.
- Combined project status and skill recommendations.
- A clearer guided workflow setup.
- Better next-action instructions.
- Simpler artifact navigation.
- Reusable and reviewable workflow draft preparation.

### Strict boundaries

Do not automatically:

- Create trusted approvals.
- Execute imported skills.
- Skip mandatory user confirmations.
- Infer missing business facts.
- Modify immutable evidence.
- Send messages.
- Access external accounts.
- Archive an active grant without a validated completion and appropriate policy controls.

A command that reduces typing but bypasses a security boundary is not an improvement.

### Measurement

Demonstrate the improved user journey with a new fictional case.

Measure actual Workbench command counts and compare with the 59-command Phase 7.5 reference.

Because the reference included six negative tests and extra discovery exploration, provide a normalized comparison separating:

- Necessary workflow commands.
- Discovery attempts.
- Deliberate test commands.
- Review/inspection commands.

Do not claim a percentage reduction unless the measurement uses comparable tasks and definitions.

---

## E. Implement safe append-only corrections

Phase 7.5 revealed an operator error: an 82-character offer message was mistakenly recorded as 80 characters.

The existing Workbench preserved that incorrect assertion, and the correction had to be carried downstream.

Introduce a **safe correction mechanism** that:

1. References the original artifact and its hash.
2. Records the error and corrected information.
3. Preserves the original artifact unchanged.
4. Requires an explanation of why the correction is needed.
5. Shows the correction in project reports and downstream summaries.
6. Rejects unrelated or mismatched corrections.
7. Does not allow corrections to silently change approved scope or workflow design.
8. Does not reinterpret historical evidence as though it were originally correct.

Corrections should be append-only, attributable, and reviewable.

If a correction affects a downstream skill's assumptions, flag downstream review or reauthorization requirements rather than silently changing its recorded inputs.

Test tampering, duplicate correction attempts, invalid paths, wrong hashes, and out-of-scope amendments.

---

## F. Improve authorization guidance

The current authorization system is appropriately strict but difficult for beginners.

Improve the presentation of permission requirements.

The Workbench should explain:

- Why authorization is necessary.
- Which exact skills the authorization covers.
- Which original source hashes are bound.
- Which fictional project is authorized.
- What the grant expires.
- What actions are excluded.
- Which decisions still require separate confirmation.
- Whether a grant is active, expired, revoked, or archived.

Provide a beginner-friendly review checklist or guided authorization packet.

**Do not create an automatic approval generator.**

The workbench may prepare an authorization request, but a separate trusted approval must still be explicitly provided and correctly registered.

An input file saying "approved" must not become valid authority.

Preserve existing code and policy protection against forged, stale, mismatched, expired, or replayed grants.

---

## G. Improve artifact navigation and readability

Help users locate their final and intermediate outputs without manually browsing deep revision directories.

Improve existing reports and summaries to provide:

- Current project status.
- Next action.
- Selected skills.
- Applied skills.
- Pending decisions.
- Actual output paths.
- Missing evidence.
- Corrections.
- Final export location.
- Authorization state.

Keep the interface compact and readable.

Do not introduce an unnecessary dashboard or front-end framework.

The standard-library Python CLI should remain the primary interface.

---

## H. Functional testing

Add focused tests for the new functionality.

Cover:

- Improved discovery and companion ranking.
- Regression against earlier frozen discovery cases.
- Pending-checkpoint recording.
- Checkpoint identity and ordering.
- Resume after interruption.
- Legacy projects without checkpoint metadata.
- Distinct software/method/evidence readiness.
- Guided workflow preparation.
- Correction creation and validation.
- Original artifact immutability.
- Correction provenance and hash checks.
- Downstream correction invalidation.
- Expired and archived authorizations.
- User-facing authorization explanations.
- Cross-project isolation.
- Invalid state transitions.
- Corrupt or missing files.
- No unauthorized external operations.

Run the existing full test suite.

Run Hub, catalog, Phase 5, 6, 6.1, 7, and 7.5 evidence checks.

Run the historical reproducibility controller.

All 158 imported skills must remain unchanged.

Do not modify historical outcomes or weaken existing checks just to obtain a passing result.

---

## I. Demonstrate the improved experience

Use **one fresh fictional GTM project**, distinct from SignalHarbor.

Suggested business:

**Company:** HarborMint Analytics

**Product:** A fictional B2B subscription platform that organizes customer onboarding delays into operational themes.

**Target market:** US B2B software companies.

**Proposed price:** $9,000 annually.

**Stage:** No paying customers.

**Objective:** Define an ICP, buyer personas, value positioning, an outbound message, QA review, and a conditional measurement plan.

Constraints:

- Fictional text only.
- Offline methods.
- No real company research.
- No outbound messaging.
- No paid tools or external integrations.
- No fabricated customer proof or campaign baseline.

Use the improved Workbench interface for the demonstration.

Create the project using the actual CLI.

Use real discovery and planning.

Prepare the exact authorization request.

**Pause for my explicit approval before applying original imported skills.**

Do not fabricate an owner decision merely to finish the demonstration.

After valid approval, apply the original methods through Codex and record actual handoffs and outcomes.

If a method requires further checkpoints, ask separately.

Measure command counts, clarity, checkpoint visibility, corrections, and final reporting.

If the task pauses awaiting authorization, save the complete evidence and report the blocked state honestly.

---

## J. Acceptance criteria

Phase 7.6 succeeds when:

1. The existing Workbench remains functional and compatible.
2. Skill discovery is measurably easier.
3. Required complementary methods are easier to find.
4. Pending checkpoints are visible when resuming.
5. Software readiness is distinguished from missing evidence.
6. The everyday workflow requires fewer unnecessary commands.
7. An append-only correction mechanism exists and preserves history.
8. Authorization information is understandable and still enforceable.
9. Artifact navigation is clearer.
10. Focused and existing regression tests pass.
11. Previous projects and evidence remain intact.
12. All 158 imported skills remain unchanged.
13. No third-party or paid dependencies are introduced.
14. The demonstration provides actual evidence rather than a fabricated success claim.

Do not call Phase 7.6 fully complete if the authorization checkpoint prevents the final demonstration from running.

Report completed engineering separately from pending owner approval.

---

## K. Evidence and GitHub delivery

Save Phase 7.6 implementation evidence under:

`validation/phase-7-6-usability/`

Include:

- `README.md`
- Root-cause and usability analysis.
- New discovery test fixtures.
- Before-and-after discovery results.
- CLI command measurements.
- Checkpoint demonstration.
- Authorization guidance.
- Append-only correction evidence.
- Regression results.
- Known limitations.
- Final readiness assessment.

If the new fictional project is authorized, include its genuine Workbench records and deliverables.

Commit implementation to:

`phase-7-6-workbench-usability`

Push the branch.

Open a pull request targeting the latest `main`.

**Do not merge the pull request.**

Return:

- PR URL.
- Commit SHA.
- Implemented improvements.
- Before-and-after discovery results.
- Actual command-count findings.
- Tests passed and failed.
- Demonstration status.
- Authorization status.
- Remaining limitations.
- Evidence paths.

## Final instruction

Make this a meaningful usability improvement, not another cosmetic update.

The Workbench should become easier for a beginner to operate through Codex, while preserving the original methods, accurate evidence, authorization controls, immutable history, and honest technical boundaries.

Do the engineering and test the actual implementation. Avoid theoretical reports, fabricated approvals, fake execution, or unnecessary large-scale reruns.