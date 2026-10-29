# Phase 8: natural-language Workbench

**The conversational operating layer is implemented. The actual NorthstarFlow
pilot is paused at its exact project-authorization boundary.** No original method
has been applied, no approval fabricated and no final GTM strategy claimed.

Base: merged Phase 7.6 `main`, commit
`6da83145b15298e98faf45db8b7859c1bed092b1`, tree
`47d2a73df9cc59f64942a3f50316a362eda7bd20`, including PR #13.
Branch: `phase-8-natural-language-workbench`. No merge is authorized.

## Start and continue through chat

Read the [beginner guide](beginner-guide.md). In a new Codex chat opened on this
repository, say:

> Help me identify likely buyers, their pains and an outbound approach for my
> fictional SaaS. It organizes sales-to-customer-success handoffs for US software
> companies, costs a proposed $15,000/year and has no paying customers. Offline
> drafts only. Use the repository Workbench and explain the next decision.

Or say “Resume my NorthstarFlow project.” Codex follows the
[operator guide](../../docs/codex-workbench-operator.md), now linked from
`AGENTS.md`, README and the first-run guide. It reads committed records and handles
valid CLI calls internally. A new session has no guaranteed memory of old chat text.

Supported examples include ICP definition, supplied-brief buyer personas, fictional
outbound email planning, copy wording review, ambiguous GTM intake and project
resume. Available-resource limits and attempted permission bypasses are explicitly
handled. Ordinary wording may need operator-authored focused discovery queries.

## What changed and what already worked

Added a repository-owned operating guide, conversation-first entrypoints, beginner
instructions, nine frozen scenarios, deterministic pre-application probes, genuine
pilot captures, a narrow evidence validator with six targeted negative tests, and
honest usability/readiness reports. [Design and reused functionality](architecture.md).

Existing Phase 7.6 discovery, overview, batch preparation, ordered checkpoints,
authorization guidance, evidence annotations, corrections, exports and resume are
reused unchanged. No Hub/Workbench runtime, catalog, import, old project, approval,
archived grant, compatibility profile or third-party dependency was changed.
The preservation check covers 2,092 existing files; only the three intended guide
entrypoint documents differ from main. All 158 imported sources remain exact.

## Actual pilot progress and pending authorization

Project: `p-5123903b80a14a03b6df0cf380e3f4ef`, revision 6,
**AWAITING_AUTHORIZATION**. [Canonical project](../../workbench/projects/p-5123903b80a14a03b6df0cf380e3f4ef/).

- [Actual intake and interpretation](pilot/intake.md).
- [Prepared workflow](pilot/workflow-draft.json): ICP → Persona → Offer → Angles → Copy → Wording QA, with specific upstream contracts.
- [Readable authorization request](pilot/authorization-request.md) and [exact packet](pilot/approval-request.json).
- [Pending full-source reviews](pilot/source-reviews-pending.json).
- [Nine real CLI receipts](pilot/commands.jsonl), [resume response](pilot/commands/08-resume.stdout) and [validation](pilot/commands/09-validate.stdout).
- [All 13 canonical files and hashes](pilot/project-inventory.json).

The next actual human decision is approval of the exact six-method fictional-text
packet for a proposed 48 hours, or requested changes. Its SHA-256 is
`e08adabd1c0c7c8dd5aaf915e7d1b99e6dfddff58fb28e470537117fbf2787a5`.
No grant exists. After real approval, a reviewer must preserve the response and
register/check its exact expiring grant before application. Compatibility policy
currently permits only the existing archived extension; any future intended new
grant also needs exact, explicit compatibility review, never a blanket exception.

Three separate original Copywriting confirmations remain ahead: direction,
subject/opener and body structure. No response to any has been invented. All other
original intake/quality requirements remain. Missing proof or other requirements
may leave outcomes PARTIAL or BLOCKED. No customer research, external account,
paid API, imported tool, upload, send or campaign execution occurred.

The explicit pause comes from Section 7 of the user's Phase 8 request:
“Stop at the exact authorization checkpoint and ask me for explicit approval before
applying original imported methods.” This is also consistent with the repository's
project-specific authorization procedure.

## Tests and compatibility

The full existing suite passes: **254 tests**. The new Phase 8 evidence boundary has
**6 passing targeted tests**; all **9 deterministic probes** pass. One actual
Codex-operated pilot reached preauthorization. No independent fresh-chat trials or
postapproval original-method applications are claimed.

Hub, catalog, original Phase 5, Phase 6.1 and
`python3 -B scripts/compatibility.py` pass. The latter retains separate exact
historical reproduction and current-code behavior checks for Phase 5/7.5.
Its historical evidence inventory verifies 367 unchanged files and preserves all
20 earlier grants plus the exact archived HarborMint addition.

| Raw current-checkout command | Observed result | Explanation / separate evidence |
|---|---|---|
| Phase 6 | FAIL | Exact AGENTS.md pin rejects the intentional operator-guide link; unchanged original checker passes in exact merged-base snapshot |
| Phase 7 | FAIL | Same exact AGENTS.md pin; unchanged original checker passes in exact merged-base snapshot |
| Phase 7.5 | FAIL | Preserved historical exact software/registry checks; version-aware current and historical checks both PASS |
| Phase 7.6 final | FAIL / reproduction unavailable | References local-only commit `a0e867b0f40c561f5e417173908be0784887b715`, absent locally and returning GitHub 404; no object/hash/expectation substituted |

The actual saved SignalHarbor and HarborMint projects both validate on current
Workbench code, including seven records each, real handoffs, final contributions
and archived authorization. [Current saved-project and exact-base checks](previous-checks.json).
These checks do not turn a failing raw historical command into a PASS. The original
checkers, historical results and pinned expectations remain unchanged. Legacy
`scripts/history.py` retains historical PASS / current PARTIAL.

Read [validation receipts](checks/results.json), [full suite log](checks/unittest.stderr),
[initial failed batch](checks-initial/results.json), [corrected command attempts](checks/attempt-results.json),
[deterministic results](deterministic-results.json), [operator assessment](operator-assessment.md),
and [Phase 8 evidence result](checks/phase8.stdout). Initial failures and routine
operator mistakes are retained, not described as product regressions.

Reproduce using `run_checks.py`, `check_previous.py`, `probe_cases.py`,
`test_evidence.py` and `check_evidence.py` in this directory. `capture.py` only wraps
actual Workbench CLI calls; it never generates reasoning, grants or human responses.
Keep this preauthorization validator frozen when later application evidence is
added; record later milestones separately rather than rewriting this result.

## Readiness and limits

The [usability comparison](usability-comparison.md) measures 0 user-typed commands,
0 planning clarifications and 9 real internal CLI calls so far. It compares the
reported Phase 7.5/7.6 journeys without claiming a generalized reduction or treating
an incomplete pilot as a finished strategy.

Engineering readiness: conversational instructions and bounded preparation/resume
checks are ready for review. Overall Phase 8 end-to-end readiness is **PENDING HUMAN
AUTHORIZATION AND ACTUAL APPLICATION**. Method fidelity and deliverable quality
are NOT_EVALUATED; customer proof and commercial effectiveness are UNVERIFIED.

Limits: operator judgment remains essential; retrieval is rule-based; source quality
can conflict with fictional/no-proof scope; grant registration remains reviewed
policy work; responses are operator-attributed rather than authenticated identities;
committed records cannot preserve unsaved chat context. Independent novice testing,
fresh-chat instruction adherence and final artifact usefulness remain unmeasured.
The unavailable local-only Phase 7.6 pin and expected raw documentation/software-pin
failures remain explicit compatibility limitations. No automatic merge or campaign
execution is included.
