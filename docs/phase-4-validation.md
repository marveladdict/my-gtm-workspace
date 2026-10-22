# Phase 4 validation record

**Current scope:** the earlier runs below are historical. The instruction-use correction now permits reviewed original Markdown application separately from the blocked legacy code adapter. See [the restriction audit](skill-use-restriction-audit.md), [inventory](skill-use-inventory.md), and [actual imported-skill application](../experiments/imported-icp-application/result.md). No source bytes or catalog records were changed. Later policy/renderer changes do not rewrite historical saved output/code hashes.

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

## Imported instruction-use correction

The owner requested direct use of collected skills, rather than a separate replacement workflow. AGENTS and current policy now distinguish instruction application, imported local code/tools, and external actions. The latter capabilities are not granted by an instruction review. The native-directory copy guard and legacy code-adapter allowlist remain; they do not prohibit reviewed in-place Markdown use.

Observed validation on 2026-10-22:

- All 87 automated tests passed: the preceding 73 plus 14 instruction-use/metadata boundary regressions. No skips or expected failures.
- Hub validation and the original catalog validator passed. The current-hash overlay covers all 158 imports.
- All source files and existing catalog files match corrective commit `6b35622`; no third-party bytes were modified or added to native roots. The legacy code-adapter allowlist remains empty.
- Original icp-definer was explicitly read/applied by the current Codex conversation to a new fictional CivicBinder brief. Its actual three hypotheses, four-dimension scores, top-two cards and evidence limitations are recorded in [the result](../experiments/imported-icp-application/result.md), with [qualitative review](../experiments/imported-icp-application/evaluation.md). No independent-workshop schema or Python ICP engine generated it.
- Collection full-text assessment: 42 scoped local text methods, 50 missing-resource workflows, 48 installation pointers, 14 external-access workflows, 4 local-tool workflows. Only original icp-definer has the focused instruction-use approval and observed application in this change.
- Source/license of that import remain unknown; no express private-use restriction was identified. The narrow owner-authorized in-place use is not a license grant or redistribution permission. No imported tool, service/account, live data or payment was used.
- All 413 owned-document local links resolved before this appended record; links added in this record are checked in the final delivery check. Whitespace checks passed.

The tests validate structure, current source binding, inventory coverage, capability separation, legacy-gate compatibility, and saved method/scoring shape. They do not establish model fidelity in every future task, legal clearance, research accuracy, or market validation.
