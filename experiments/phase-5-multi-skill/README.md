# Phase 5: actual multi-skill GTM applications

Two new fictional businesses were completed by Codex applying reviewed originals in place. [ReleaseLatch](scenario-1/strategy.md) uses five skills; [VectorBridge Validation](scenario-2/strategy.md) uses four. There are thirteen skill-to-skill handoffs and nine final-synthesis contributions. These are model-operated applications, not Python-generated GTM answers or live campaigns. See [assessment](summary.md) and [architecture](architecture.md).

## What runs automatically

From repository root, Python standard library only:

```bash
python3 -B scripts/hub.py workflow-plan "Define an ICP and buyer personas for a fictional industrial service." --json
python3 -B scripts/hub.py workflow-check experiments/phase-5-multi-skill/scenario-1 --json
python3 -B scripts/hub.py workflow-check experiments/phase-5-multi-skill/scenario-2 --json
python3 -B experiments/phase-5-multi-skill/validation/check_evidence.py
python3 -B scripts/hub.py validate --json
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

The first command invokes `Hub.discover` and waits for a Codex design. No original skill is applied by a CLI command. The checks replay discovery, validate source/review/artifact bindings and exact excerpts, and reject missing dependencies or invented result fields. They do not regenerate recommendations. The older 42 functional skill cases are retained, not repeated.

Replay a saved design without reasoning or operations:

```bash
python3 -B scripts/hub.py workflow-plan "Develop a client-acquisition strategy for fictional VectorBridge Validation: define ICP, decision-maker personas, service packaging with scope exclusions, and relevant demand triggers; prioritize employer accounts, draft initial emails and define qualification/meeting handoff." --brief experiments/phase-5-multi-skill/scenario-2/brief.json --design experiments/phase-5-multi-skill/scenario-2/design.json --json
```

## Repeat the workflow for a new fictional assignment

1. Read AGENTS.md and the review procedure. Save a new `brief.json` with `fictional: true`, product, price, constraints, evidence IDs and unknowns. Invented evidence must be labeled synthetic at creation, never represented as live observation. Do not reuse a prior answer as a new execution.
2. Run `workflow-plan` on the natural-language objective. Codex examines real discovery results. If an explicit deliverable is underrepresented, add a natural-language query under design `queries`; those queries also call the same discovery engine and are saved raw. Document why the decomposition reflects the user's objective. There is no second selector in Python.
3. Codex reads every chosen original in full, checks optional/required references and source hashes, and records an individual current-scope review in the new run's evidence. Register an applicable, expiring per-run grant in `hub/workflow-authorizations.json` under reviewed owner-authorized policy; do not promote scenario approvals into the global overlay. Past tests and the standing ICP decision do not authorize a new workflow. Explicit restrictions, missing core resources and unresolved safety issues block the affected scope. Keep originals/catalog byte-for-byte intact; do not copy skill text into the evidence tree.
4. Codex writes `design.json` with a `steps` array: each step has `id`, catalog `skill` ID/slug, `depends_on` IDs, required brief keys in `requires`, and a specific `reason`. The plan topologically sorts the graph and rejects cycles, unknown producers, repeated skills and choices absent from discovery. `queries` is optional. The two saved designs are working examples, not fixed pipelines.
5. Run `workflow-plan "<objective>" --brief <brief.json> --design <design.json> --authorization <registered-id> --run-id <new-run-id> --run-dir <authorized-directory> --json > <new-run>/plan.json`. Inspect `blocked`, `needs_information` and `review_required` before reasoning. Without a new matching grant the plan cannot become ready. A `ready_for_codex` plan still has every step `not_executed`.
6. For each ordered step, save actual `applications/<id>/input.json` before applying it. Include the full brief/hash and handoff array from existing upstream outputs. Read those inputs, apply the complete original using Codex reasoning, and save `output.md`. Respect mandatory stakeholder decisions; stop or choose an authorized alternative when required. Do not interpret the plan's readiness as a person's confirmation.
7. After writing, review the output against the original. Save `record.json` with identity/hash, current review snapshot, reason, actual execution account, input/output path+hash, method requirements and supporting output excerpts, handoffs, incomplete requirements, same-model evaluation findings and PASS/PARTIAL/FAIL/BLOCKED. Optional files go in `additional_artifacts` with hashes. Existing record examples show the exact schema. A missing required step cannot be marked PASS.
8. Codex reads the outputs and authors the consolidated strategy. Save `synthesis-input.json` with a brief hash and one contribution per skill output, then `run.json` with ordered record paths, final/synthesis hashes, operator, status and explicit action declarations. Run `workflow-check`. Four or more actual successful/partial distinct applications are required; blocked/failed placeholders cannot pad the minimum.
9. Review semantic quality separately. Record limitations and remediation; tests cannot certify faithful model reasoning, commercialization or market truth. A new same-model run is a new manual application, not a deterministic reproduction of these answers.

Permission correction: the global overlay is restored byte-for-byte to the PR base, including the original ICP standing decision. The original Phase 5 plans, reviews, records, inputs and outputs remain historical evidence. Each scenario now has a separate `authorization.json` referring to an archived, snapshot-bound validation-only registry entry. `workflow-check` validates that history; re-running `workflow-plan` without a new grant returns a current review requirement. See [the enforced permission model](../../docs/skill-review-and-activation.md#multi-skill-run-authorization) and [correction report](validation/permission-fix/README.md).

Each handoff/contribution contains producer, consumer, source artifact/hash, exact source excerpt, exact downstream excerpt, data used, transformations, omissions and uncertainties. This binds the evidence but cannot prove meaningful interpretation; read both excerpts in context. Each scenario's records include seven/six such actual transfers.

## Scope and evidence map

- [Starting base/protected-file hashes](validation/baseline.json): exact latest main `84176b8b691b290fa32db3512d43a025c2d070df`; shell fetch failed, connector reconstruction verified Git object IDs. Previous branch preserved; local base is shallow.
- [Current-case instruction reviews](validation/instruction-reviews.json): six originals read/reviewed, nine applications; unresolved provenance/license retained, no rights grant inferred.
- `scenario-*/plan.json`: actual raw discovery responses plus Codex-selected DAG/review snapshots. Discovery covers the objective and any supplemental deliverable query; not all candidates were applied.
- `scenario-*/applications/*/`: saved inputs, model-authored outputs and records; `run.json` indexes the complete runs.
- `scenario-*/evaluation.md`: same-model qualitative assessment, separate from integrity checks.
- [Robustness records](validation/robustness/results.json): a third, different planning request, missing-information case and unavailable-service case, with raw stdout/stderr and argv.
- `validation/*`: check script, final logs, result summaries and preservation evidence.

Some unselected originals suggest ColdIQ for live signal sourcing ([service reference](https://coldiq.com/marketplace)); there is no connected account or live sourcing in these cases. No imports, vendor commands, emails, CRM edits, purchases, private accounts or confidential data were used. GitHub repository acquisition/delivery is separately authorized engineering work; run `external_actions: []` declarations describe GTM business actions, not that Git transport was unused.
