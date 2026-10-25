# Phase 6: offline scale and reliability evidence

Read the [Phase6 report](reports/phase-6-report.md),[frozen methodology](test-design.md) and [defect/limitations register](failures/defects.md). Results separate deterministic software checks from actual Codex reasoning. No third-party package,model API,live company research,outreach or external GTM service was used.

## Inspect actual applications

| Fictional business | Strategy | Four original methods |
| --- | --- | --- |
| QuayLedger / SaaS | [run1](applications/run-1/strategy.md) | ICP,persona,offer,triggers |
| ForgeSpan / staffing | [run2](applications/run-2/strategy.md) | ICP,persona,offer,triggers |
| MarginWeave / consulting | [run3](applications/run-3/strategy.md) | ICP,persona,offer,triggers |
| ThermaRail / industrial | [run4](applications/run-4/strategy.md) | ICP,persona,offer,triggers |
| ClearTrellis / fintech | [run5](applications/run-5/strategy.md) | ICP,persona,offer,triggers |
| ClinicHarbor / healthcare administration | [run6](applications/run-6/strategy.md) | ICP,persona,offer,triggers |
| BastionFern / cybersecurity | [run7](applications/run-7/strategy.md) | ICP,persona,offer,triggers |
| CraftOrbit / training | [run8](applications/run-8/strategy.md) | ICP,persona,offer,triggers |

Each directory contains its brief,design,raw-discovery plan,new per-run review and authorization receipt,actual stage inputs/outputs/records,synthesis input,strategy and separate same-model review. Active snapshots are audit evidence; the trusted registry now archives every completed grant. New applications need a new applicable reviewed grant; none of these receipts authorize a repeat.

## Reproduce software checks

Run from repository root,Python standard library only. Capture validator output outside the repository or in memory before saving JSON; the repository validator scans JSON files and rejects unfinished redirects.

```bash
python3 -B -m unittest discover -s tests -v
python3 -B scripts/catalog.py validate
python3 -B scripts/hub.py validate --json
python3 -B experiments/phase-5-multi-skill/validation/check_evidence.py
python3 -B validation/phase-6-scale/scripts/check_evidence.py
python3 -B validation/phase-6-scale/scripts/revalidate_history.py
python3 -B validation/phase-6-scale/scripts/negative_suite.py
python3 -B validation/phase-6-scale/scripts/evaluate.py discovery --label replay
python3 -B validation/phase-6-scale/scripts/evaluate.py discovery --holdout --label replay-holdout
python3 -B validation/phase-6-scale/scripts/evaluate.py planning --label replay
python3 -B validation/phase-6-scale/scripts/benchmark.py
```

`freeze.py`,`planning_fixtures.py` and`application_fixtures.py` show exactly how the frozen inputs were authored. They use exclusive-create and intentionally fail if fixtures already exist. Do not regenerate or edit expectations to match predictions. Benchmark timings vary by machine; expected statuses and returned ranks should remain consistent on the pinned code.

The untouched older `validation/functional-tests/check_evidence.py` pins historical AGENTS/code. It fails on the current tree at baseline;`revalidate_history.py` copies its untouched evidence into a temporary fixture and restores only four exact hash-matched historical policy/code files before running it. It does not waive assertions,change old evidence or claim current-code success for that checker. Current source/history preservation is checked separately by the Phase6 checker.

## Reproduce reasoning honestly

Python cannot regenerate these GTM answers. To perform another application,save a new fictional brief/design,read complete exact original files,review their current hashes and necessary resources,and register a new applicable owner-authorized expiring grant through reviewed policy. `workflow-plan`/`require_run_capability` must approve that exact run. Codex then authors each output after reading the saved input and prior outputs; a mandatory original checkpoint still needs its actual decision.

`application_evidence.py start` saves an authorized stage input,`finish` binds a manually authored output and separate assessment,`synthesis` saves full upstream outputs before authoring the strategy,and`finalize` binds that strategy. These utilities never create grants or substantive GTM content. The one-time policy edit was a reviewed application of the current user's explicit Phase6 scope,not an input-driven auto-approval function. After completion,archive the exact plan/manifest for validation only. No active permission is retained to make old checks pass.

All original158 imports,catalog,standing overlay,repository instructions and prior evidence are preserved. Source licenses/provenance remain unresolved; private in-place interpretation establishes no redistribution permission. Structural PASS is not independent semantic validation,production readiness or proven commercial effectiveness.
