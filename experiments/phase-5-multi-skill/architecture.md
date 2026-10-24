# Actual architecture and boundaries

`scripts/hub.py workflow-plan` → `hub.multi_skill.prepare` → existing `Hub.discover`. No model SDK, subprocess dispatch, vendor account or imported execution adapter is added. Python accepts ordinary-language intake; the existing deterministic discovery engine interprets bounded facets and ranks catalog records. Its observed benchmark success is not universal accuracy.

Codex designs the dependency graph using discovered candidates and the original instructions, with optional natural-language deliverable queries. Python validates selections and orders the graph; it does not infer dependencies or choose a hardcoded sequence. The original Phase 3 `plan` command remains a separate template planner. `workflow-plan` adds a discovery-backed work order for a model operator, preserving those existing commands.

```mermaid
flowchart TD
    A[Objective and fictional brief] --> B[Existing Python discovery]
    B --> C[Codex selects and reads full originals]
    C --> D[Hash-bound review and Codex dependency design]
    D --> E[Python validates plan and reports blockers]
    E --> F[Codex applies each original in order]
    F --> G[Actual output becomes next saved input]
    G --> F
    G --> H[Codex final strategy and same-model assessment]
    H --> I[Python validates hashes and handoff excerpts]
```

## Responsibility and status

| Responsibility | Operator | Evidence / boundary |
| --- | --- | --- |
| Catalog/hash/review inspection, retrieval | Python | Existing Hub checks all158 identities and source hashes |
| Deliverable decomposition, selection, dependencies | Codex | `design.json`, raw discovery and selection reasons; no silent fixed pipeline |
| Read complete original and decide safe local scope | Codex | Six current-case review records; no code/action permission inherited |
| Readiness and dependency validation | Python | `ready_for_codex`, `needs_information`, `review_required`, `blocked`; never executed |
| Apply original method and use upstream outputs | Codex | Actual inputs, outputs, per-method excerpts and records |
| Final synthesis and semantic review | Codex | Strategy plus separate same-model evaluation |
| Structural integrity and replay | Python | `workflow-check`, preservation and robustness validator |
| External operations | No operator in this system | Remain blocked; no capability/integration added |

Every dependency must have a matching artifact handoff; a final strategy must consume every applied output. Source and downstream excerpts must actually exist. A plan/review/source drift, missing file, changed hash, bad graph, path escape or symlink fails validation. Result files bind the original instruction path/hash without republishing its Markdown.

Readiness is assessed from current technical compatibility, fictional scope and a new matching per-run authorization, then missing brief fields. The code checks run identity/directory, objective, brief, design, expiry, source hashes, current blockers and complete review evidence against the reviewed registry. Standing individual ICP permission cannot satisfy workflow authorization. The two completed Phase 5 grants are archived for historical validation only; they can never make a new plan ready. Saved review flags are data, not authority. A mandatory human checkpoint inside an original still requires that actual decision; a repository review is not approval of messaging direction. The earlier campaign-copywriting checkpoint was not waived or selected for these runs. Initial email bodies are clearly identified final synthesis using the reviewed targeting, persona, trigger, angle/offer outputs.

Historical checking replays discovery with the pinned historical review metadata and compares the retrieval/design structure; it does not require or restore obsolete global approvals. The registry independently pins the original plan and manifest and verifies every original-method review. Preserved robustness logs are compared on retrieval/design and expected current blocker status, excluding superseded permission-display fields. New authorization receipts are separate from the original generated outputs.

## Technical and commercial limits

1. No autonomous LLM integration: Codex must read, select, apply and record every step. New GTM outputs are nondeterministic manual applications; only retrieval/integrity checks replay deterministically.
2. Evidence is authored in the same session. Hashes detect drift, not false declarations. Excerpt presence cannot establish faithful semantics; `external_actions: []` is a scoped declaration, not an authenticated network audit. The code has no business-operation dispatch path.
3. Semantic review uses the same model that wrote the work. Independent GTM review, buyer interviews and live experiments are required before effectiveness claims.
4. All commercial inputs are fictional. TAM, reachability, budget, authority, willingness to pay, customer proof, sender health and candidate availability remain unknown. Prototype integrations and vendor feature claims are unverified.
5. Provenance/licenses remain unresolved; reviews cover owner-requested interpretation of existing originals only. No installation, import or redistribution clearance is implied.
6. Missing optional experiment power/examples references limit sample-size confidence. Sample thresholds are source heuristics; the plan does not claim statistical power or a winner. Launch/scoring services and production baselines remain blocked.

The scenario plans are intentionally different: SaaS adds three-angle generation and a controlled opener plan; services adds outcome-led recruitment packaging and qualification/meeting specifications. The third request retrieves LinkedIn/phone methods and stops for current reviews. This demonstrates bounded adaptation with Codex in the loop, not universal autonomous orchestration or live integration readiness.
