# Actual validation results and compatibility investigation

These are observed checks from the completed **local** NorthstarFlow checkout.
They are not claims about remote CI or a complete published saved-state export.
The full raw receipts and historical evidence remain local and unchanged.

## Two compatibility failures

Both original failing tests were reproduced before the run was archived:

- `test_current_only_diagnostic_never_claims_historical_pass`
- `test_exact_historical_reproduction_and_current_behavior_are_separate`

Both failed with `Unexpected registry extension count.` The historical baseline
contains 20 grants. The current compatibility profile allowed one exact archived
addition, HarborMint. The active NorthstarFlow grant made a second addition. The
closed-world profile rejected it before reproduction. The failures did not show
that an old output was modified. Accepting an active grant into that archived-only
allowlist would have weakened the boundary, so that was not done.

After genuine completion, sealing and project validation, the existing NorthstarFlow
grant was reduced to historical validation only and bound to its exact sealed plan
and run-manifest bytes. Its original expiry, inputs, source/review bindings and all
21 preceding grants were retained. A separately documented local policy review
added only that exact archive to the current compatibility profile. Historical
commit/checker/software pins and the HarborMint entry were unchanged. No wildcard,
active-grant allowance, ignored capability or rewritten historical assertion was
introduced.

Both original tests then passed unchanged. Three appended local guard tests also
passed: a matching profile hash cannot make an active addition historical; all six
archived sources deny new application; a different manifest is rejected. The local
full suite passed **257/257**, including all 254 existing tests and those three guards.
The original observed **252/254** receipt and both before/after targeted receipts
are retained. No previous failure is retroactively relabeled as passing.

These local policy changes, raw receipts and appended tests are not published in
this restricted output/results package. The PR runtime remains at its earlier
published code/policy state. The full local 257-test result must not be presented
as a result of this narrower PR tree.

## All observed outcomes

| Check on the complete local checkout | Actual result |
|---|---|
| Current project/run validator | PASS: six recorded outputs, ten handoffs and six final contributions |
| Three mandatory copy checkpoints | Actual separate confirmations recorded in order |
| Current completed-evidence check | PASS after the counting correction described below |
| Full unit suite | PASS: 257/257; original 254 plus three added guards |
| Two compatibility tests | FAIL before exact archive review; PASS after |
| Compatibility controller | PASS: historical reproduction and current behavior reported separately; 367 historical evidence files byte-identical |
| Hub and catalog | PASS |
| Original Phase 5 and Phase 6.1 | PASS |
| Raw Phase 6 and Phase 7 | FAIL: unchanged old AGENTS.md pins |
| Raw Phase 7.5 | FAIL: historical exact software/registry assertions remain unchanged |
| Raw Phase 7.6 final | FAIL: unavailable local-only Git reference; no fake object or replacement expectation |
| Frozen Phase 8 preauthorization checker | FAIL on evolved protected-main boundary; current first error is the reviewed historical-compatibility guide update |
| Legacy history | Historical PASS / current PARTIAL |
| Staged whitespace | FAIL: six generated summary lines have trailing spaces; immutable export/manifest preserved |
| Wording | FLAGGED_USER_DIRECTED_OPENER: `Sales` remains once per actual body |
| Copy shipping quality | UNMET: same-model original rubric 50/100, below 85+ |

The new local evidence checker initially counted all 161 library Markdown files as
imported methods; three were documentation. Its first failed source and receipt
were preserved. The correction uses the unchanged catalog's 158 imported identities
while retaining complete prior-file preservation. Its original-test-prefix newline
reconstruction was also corrected. No older checker, test assertion, source hash,
historical evidence or security control was weakened to obtain a pass.

The whitespace warning was detected only once new generated exports were staged;
the earlier tracked-file check had passed. The generated immutable summary was not
edited to hide the warning. Its failure remains recorded.

## Workflow usefulness and limits

The owner made decisions in chat and typed no Python commands. Codex operated the
existing storage/validation commands and authored actual method outputs. The pilot
used 44 genuine CLI calls across its saved milestones. Initial broad discovery
needed focused Codex queries; an earlier prompt-versus-execution clarification and
interruption remain in the local chronology.

The useful result is a concrete audience/role hypothesis, tentative positioning,
approved fictional conversation, illustrative resource and honest QA. It is one
assisted pilot, not an independent beginner study or evidence of general command
reduction. Prior phases already allowed no user-typed CLI. Hash/structural checks
do not prove reasoning quality, demand, deliverability or commercial effectiveness.

No email was sent and no campaign launched. No PR merge is authorized or performed.
Automatic review rejected publication of internal metadata/inventories. This package
contains the authorized final deliverables and validation report only; full saved
state and raw audit reproduction remain local. That publication limitation is not
silently converted into a passing remote audit or a complete saved-project export.
