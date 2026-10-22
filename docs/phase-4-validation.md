# Phase 4 validation record

Phase 4 starts from current main after Phase 3 merge PR #3, on `phase-4-controlled-skill-pilot`. Delivery status and commit/PR details are reported in the task handoff. No imported skill activation or original-skill execution is authorized.

The independent adapter's actual result is saved under `experiments/phase-4-icp-pilot/`; its input and adapter hashes distinguish it from a hand-authored expected answer. It computes coverage/filter/persona outputs from supplied fiction, records quality outcomes, and labels all market assumptions. It does not run imported Markdown.

Tests cover unapproved execution, stale skill/adapter hashes, post-load source-byte changes, missing resources/rights, pointers, arbitrary adapter strings, command-like text, missing/malformed inputs, useful output changes, exclusion filters, human-action boundaries, inactive references, CLI behavior, and regression compatibility. A positive case uses fabricated approval/readiness files in a temporary fixture; the real allowlist stays empty.

Reproduce:

```bash
python3 -B scripts/hub.py validate
python3 scripts/catalog.py validate
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 -B scripts/hub.py pilot icp-definer
```

`execute-approved icp-definer` is expected to fail, exit 2, with documented blockers. This is an intentional negative check, not a failed pilot. Local adapter success cannot establish original-skill readiness, source authenticity, usage rights, real customer fit, external integration functionality, or measured GTM performance. Credential checks are limited patterns, not exhaustive assurance.

## Observed final results

- All 61 tests passed: the 42 existing Phase 2/3 tests and 19 Phase 4 tests. No tests skipped or expected failures.
- Hub/catalog validation passed; original catalog and all 158 source references remain unchanged.
- The post-test HarborOps pilot returned demonstration_complete / passed, original execution false, activation false, and original readiness blocked.
- Current execute-approved attempt was intentionally rejected with exit code 2.
- Saved JSON/Markdown reproduce exactly; review-package adapter hash matches current code; the real approval list remains empty.
- All 224 owned-document links resolve and Git whitespace checks pass.

The positive execution fixture did not modify real repository approval state. The independent output contains 3 fictional input-derived hypotheses, coverage points 8/5/3, and two shortlisted study candidates. Those scores and QA results are not evidence of original-skill execution, validated customer demand, or actual commercial performance.
