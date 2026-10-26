# Functional and regression results

Final full suite: **211 PASS, 0 failures, 0 errors**, including all 168 existing tests and 43 workbench tests. The final observed runtime and full output are in `results/test-summary.json` and `results/unittest.txt`. The unchanged starting baseline had 168 passing tests.

The new tests cover plain-English intake and ID uniqueness; real discovery integration; objective/constraint conflicts; DAGs and missing fields; exact grants, expiry and changed-scope rejection; actual artifacts/excerpts/additional files; complete upstream input preservation; synthesis contributions; path/symlink/cross-project isolation; hash corruption and missing files; resume and repeated operations; strict state transitions and completion invariants; user-facing errors; final export requirements and earlier-export integrity.

The first 32-test workbench run had two errors, preserved in `results/focused-initial.txt`. One exposed a legitimate missing-information → planning transition after completing intake; the state table was corrected. The other was a test setup error that tried writing an inbox file before begin; the test now calls record directly and checks the intended refusal. No permission or artifact checks were removed. Later review added independent constraint-length limits, terminal-control rejection, closed-input errors and stricter state/record invariants. The final 43 focused tests pass in `results/focused-final.txt`.

All current required validators return successful exit codes:

| Check | Observed result |
|---|---|
| Hub | passed |
| Catalog | PASS |
| Phase 5 evidence | PASS |
| Phase 6 evidence | PASS |
| Phase 6.1 evidence | PASS |
| Phase 7 evidence | PASS |
| Versioned historical audit | PARTIAL overall: historical reproducibility PASS, current-code compatibility PARTIAL |

The historical compatibility distinction is expected and unchanged. Its original checker is run in a pinned historical snapshot; it is not relabeled a direct pass on changed current code. Exact stdout/stderr and commands are indexed by `results/validators.json`.

The Phase 7 checker verifies all 158 imports and 172 protected files, unchanged standing policy and old grants, three exact archived run scopes, 13 actual application records (11 PASS/2 PARTIAL), nine distinct originals, 18 full-text step handoffs, 13 final contributions, constrained angle format and null experiment results. It binds 72 saved CLI captures to readable receipts and compressed raw outputs. All three projects resumed and validated in new processes; archived begin attempts returned the expected denial.

Every example has a Codex-authored final strategy and supporting artifacts. A and C are PARTIAL due their stated experiment inputs; B is complete only for hypothetical offline text scope. Unit tests use synthetic output strings and temporary policy fixtures; they do not count as original method executions. Qualitative reviews remain same-model assessments, and no live effectiveness is proven.

The supplementary Git whitespace check reports eleven trailing spaces on empty `Incomplete:` lines in the immutable generated export summaries. Those hash-bound historical bytes were preserved; this cosmetic finding is not a failed functional validator and is not presented as a clean whitespace check.
