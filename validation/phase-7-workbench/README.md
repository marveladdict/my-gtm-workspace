# Phase 7 — practical offline GTM workbench

Implemented on `phase-7-practical-gtm-workbench`, based on exact latest-main commit `10b555c660990e2dc1ae6cb63dd32133c3539c15` (merged Phase 6.1 PR #9). Main commit, complete tree and recovered blobs were hash-verified via GitHub connector because the Git proxy was unreachable. `baseline.json` records the starting commit and source/catalog/native/policy hashes. All 158 imports and the catalog are preserved.

Start with the [first-time guide](../../docs/workbench-first-run.md). Entry point: `python3 -B scripts/workbench.py`. Read [architecture](architecture.md), [user journey/usability findings](usability.md) and [readiness assessment](readiness.md).

## Actual demonstrations

`examples.json` indexes the three canonical saved projects under `workbench/projects/`. Each includes immutable project history, real discovery/plans, approval request, actual inputs/outputs, exact source/review bindings, Codex synthesis and a compatible sealed `run/`. Human deliverables are under each project's `deliverables/export-NNNNNN/`.

| Project | Original methods | Text-scope result |
|---|---|---|
| A — AuditSprout B2B SaaS launch | ICP, personas, offer, campaign angles, experiment design | PARTIAL: no shipped baseline, effect/thresholds or launch date |
| B — CedarQuay professional services | ICP, personas, pain identifier, offer, value-proposition inventory | COMPLETED fictional text scope; no observed account research or market proof |
| C — QueueFern troubleshooting | Outbound analyst, email metrics, experiment design | PARTIAL: actual control copy and baseline/infrastructure evidence missing |

Thirteen actual original-method applications, nine distinct originals, eighteen step handoffs and thirteen final contributions are preserved. Eleven application records PASS their bounded fictional text scope; two Experiment Design records are PARTIAL. Eight distinct methods have complete fictional text applications. Live execution, launch readiness and commercial effectiveness are unverified.

The owner separately authorized these exact run IDs/sequences in this conversation. Full original reviews are under `reviews/`, the grant-at-application copies and approval are in `authorization-evidence.json`, and completed grants are archived in the existing registry. None grants new application, imported code or external action authority. Existing grants and the global review overlay are preserved.

## Recheck

```bash
python3 -B -m unittest discover -s tests -v
python3 -B scripts/hub.py validate --json
python3 -B scripts/catalog.py validate
python3 -B experiments/phase-5-multi-skill/validation/check_evidence.py
python3 -B validation/phase-6-scale/scripts/check_evidence.py
python3 -B validation/phase-6-1/scripts/check_evidence.py
python3 -B scripts/history.py
python3 -B validation/phase-7-workbench/check_evidence.py
```

`results/` contains exact test/check logs and machine-readable summaries. `functional-commands.json`, `authorization-commands.json` and `execution-commands.json` record the real CLI calls. The versioned historical audit distinguishes reproducibility PASS from current-code compatibility PARTIAL; that PARTIAL is retained honestly. Automated checks establish structure/bindings and selected arithmetic/format, not faithful reasoning or independent business quality.

The readable command receipts point to exact gzip-compressed captures under `logs/`, including each original stdout/stderr/exit code. The Phase 7 checker validates their hashes and indices. These are reviewable subprocess records, not authenticated execution attestations. See the separate [qualitative readback](quality-review.md).
