# Phase 7.6 — Workbench usability

**Engineering implemented; demonstration awaiting explicit authorization; overall PARTIAL.** No imported method has been applied to HarborMint, and no grant has been registered. PR must remain unmerged.

Base: main **4124294954af240772fc0147343f69fa17e7166e**, including merged PR #11. Branch: `phase-7-6-workbench-usability`. Catalog: 158 unchanged originals. Prior protected files: 1,602 unchanged. Existing grants and global reviews unchanged.

- [Root causes and implementation](root-cause-and-changes.md)
- [Discovery before/after and prior regressions](discovery-results.md): 48 new frozen cases; primary top-one 22/38 → 38/38; all-target top-five 27/55 → 55/55; companion 3/17 → 17/17. Bounded fixture results, with old strict relevance limitations disclosed.
- [Actual CLI measurements](command-measurements.md): six calls to preauthorization (three workflow, two inspection, one expected rejection); Phase 7.5 reference 59 full / 31 comparable-stage prefix. No full-journey percentage claim.
- [Checkpoint and append-only correction demonstrations](checkpoint-and-correction-evidence.md): explicit software fixtures, never fabricated owner responses for the real project.
- [Regression results](regression-results.md): 246 tests PASS; Phase 7.5 direct code-pin failure and historical/current compatibility distinctions retained.
- [Pending exact source reviews](source-review-notes.md)
- [HarborMint authorization request](demo/authorization-request.md), [machine packet](demo/approval-request.json), [guidance](demo/authorization-guidance.json), [reviewable design](demo/workflow-draft.json)
- [Known limits and final readiness](known-limitations-and-readiness.md)
- [Owner's original request](owner-request.md)

Real project: `p-7a1f363b93d84bdb8b05ed9a259f9e2f`, saved under `workbench/projects/` through the actual CLI. All six steps are not executed, all three actual copy requests are not recorded, and begin before authorization returned expected exit 2. Actual CLI stdout/stderr and argv are retained in `demo/commands.jsonl.gz`; API software fixture receipts are separately labeled. No real research, sending, paid API, imported code or live customer data was used.

Run `python3 -B validation/phase-7-6-usability/check_evidence.py` for the new read-only evidence checks. Use `results/` for the raw full-suite, validator and discovery receipts; use the repository [first-run guide](../../docs/workbench-first-run.md) for the simplified CLI journey. The original grant/review/skill files and all earlier evidence are byte-protected in `baseline.json`.
