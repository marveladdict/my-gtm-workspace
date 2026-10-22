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

## Corrective implementation and observed behavior

The prior 61-test pilot was a deterministic check/count over prewritten segment hypotheses. It remains preserved as a legacy teaching example and is not evidence of dynamic ICP generation or original-skill execution.

The correction adds one independently authored native-compatible Codex workflow and small optional brief/response checkers. The current Codex conversation explicitly read the workflow and generated two tailored hypotheses each for three new plain fictional descriptions: SaaS support/engineering handoffs, temporary CNC/maintenance staffing, and on-premise factory motor monitoring. No Python scenario routing or prewritten answer was used to generate new recommendations. Raw briefs, model responses, and a separate qualitative self-review are recorded in experiments/phase-4-correction/. Automatic native discovery in a fresh cloud task was not verified.

Observed checks:

- 73 tests passed: the 61 previous tests (with the inactive-area assertion updated to permit only the exact new original workflow) plus 12 new contract/safety regressions. No skips or expected failures.
- All three response checks passed exact brief/hash, quote membership, structure, inferred-role/signal labels, and empty external-action/imported-skill declarations. These checks do not grade semantic truth or model performance.
- Logical evaluation reviewed each recommendation against the supplied fiction and recorded weak assumptions/counterexamples. It is Codex self-review, not independent evaluation or customer validation.
- Hub and catalog validation passed. All 158 imports and catalog records are unchanged; legacy pilot code/output/approval stores are unchanged and the imported allowlist remains empty.
- Only the exact independently authored native SKILL.md path/hash is accepted; unexpected files, changed bytes, and symlinks fail the active-area policy. No imported skill was activated.
- All 240 owned-document links resolve, and Git whitespace checks pass.
- Read-only inspection of public Codex source and a possible related skill collection occurred under the corrective review request. No external accounts, paid APIs, model subprocess, installation, imported instruction execution, or real customer data were used. Source/rights of imported icp-definer remain unknown.

Native instructions guide Codex reasoning; they are not an OS sandbox. New fictional descriptions can be analyzed in chat without JSON or prewritten segments. The Python CLI alone has no LLM and honestly reports that it only prepares/checks data. No code test is claimed as proof of unrestricted dynamic reasoning.
