# Regression results and historical limits

The pre-change main suite passed **211 tests**. The final suite passed **246 tests**, including **35 new focused tests**, in 120.808 seconds with zero failures/errors. Exact argv and logs are in `results/full-tests.json`, `.stdout` and `.stderr`. Initial focused attempts exposed a missing copied review fixture and a misplaced test-only statement; those fixture errors were corrected, then the complete suite passed. Initial logs remain for transparency. No product check was weakened to clear them.

| Check | Current result |
|---|---|
| Hub validate, including collection/review/capability integrity | PASS |
| Catalog validate | PASS; 158 imports preserved |
| Phase 5 evidence | PASS |
| Phase 6 evidence | PASS |
| Phase 6.1 evidence | PASS |
| Phase 7 evidence and saved projects | PASS |
| Phase 7.5 unchanged checker directly on changed code | FAIL, exit 1: its historical code-hash pins differ |
| Phase 7.5 unchanged checker at exact frozen main 4124294 | PASS |
| Actual saved SignalHarbor under current Workbench | PASS, underlying GTM outcome remains PARTIAL |
| Original historical reproducibility controller | PARTIAL overall; pinned reproducibility PASS, current compatibility PARTIAL |

The direct Phase 7.5 failure is not hidden or called a current-tree PASS. `recheck_phase75.py` first verifies all 1,602 protected files, reproduces the exact old Git blobs in a temporary audit directory and runs the original unchanged checker. It separately validates the actual current saved project. No historical checker, outcome, grant or project was rewritten. This is audit reproduction, not an alternate working checkout or execution authority.

The older historical controller's current compatibility remains PARTIAL because historical code/policy differs from present implementation; its own detailed result is retained in `results/history.stdout`. Its frozen records stay unchanged. Expected permission rejection checks are test successes, not commercial evidence. The actual new demo has no authorized application or generated method output.

All regression argv, times and actual exits appear in `results/regression-checks.json`; individual stdout/stderr files include the direct failure. The source-preservation baseline and Phase 7.6 evidence checker independently verify byte identity. Discovery regressions and strict relevance-counter limitations are reported separately in `discovery-results.md`.
