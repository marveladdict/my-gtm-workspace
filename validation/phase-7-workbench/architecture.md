# Implementation and design decisions

`hub/workbench.py` adds persistent project operations around `Hub.discover`, `multi_skill.prepare`, `ordered`, `local_file`, `digest`, `require_run_capability` and `check_run`. `scripts/workbench.py` is a standard-library argparse entry point. Existing discovery, catalog, approval code and historical evidence are unchanged. No packages, databases, model SDKs, cloud services or imported scripts are added.

Codex selects complementary methods using discovery and `add-step`, supplies reasons, inputs, outputs and handoff contracts. This design decision remains explicit: a deterministic CLI does not infer a complete business strategy. Plain-English intake, simple field answers and commands replace manual JSON assembly. There is no decorative UI or model executor.

## Storage and transactions

Each random UUID project lives under `workbench/projects/p-.../`. A saved revision contains a complete state object, event name, previous-state byte hash, cumulative artifact hash map and operation-specific files. `CURRENT` binds the latest revision and state byte hash. Writes hold an exclusive directory lock, build a staging directory, rename it into a numbered immutable revision, then atomically replace CURRENT. It fails on unpublished-number collisions instead of overwriting evidence.

Loading checks the full revision chain, state vocabulary, transitions, every artifact and each historical export. Relative regular-file rules reject symlinks and escaping references; project and step IDs cannot contain slashes. Cross-project inbox references are not accepted. Inbox files are mutable operator drafts; record copies bytes into immutable evidence. Every export gets its own directory and manifest, so a planning export does not hide a later final strategy.

Atomic rename prevents partial visible transactions, but this is not a transactional database or a power-loss durability guarantee. Abandoned locks/staging/unpublished revisions require inspection after a crash. Hashes detect accidental edits; an owner able to rewrite code/policy and the entire chain could forge evidence. No identity-attested execution log is claimed.

## States and authority

The validated state vocabulary is PLANNED, NEEDS_INFORMATION, AWAITING_AUTHORIZATION, READY_FOR_CODEX, IN_PROGRESS, COMPLETED, PARTIAL, BLOCKED and FAILED. State is derived from inputs, original planner readiness, actual records and final outputs; no public “mark completed” command exists. Saved history validates transitions; completion cannot return to planning. Readiness is recomputed from current registry state on resume because grants expire/revoke. A completed archived run remains complete evidence, while any attempt to begin again fails.

Objective plus constraints use Phase 6.1 contradiction review. Per-deliverable decomposition queries retain the existing planner's conflict checks. Patterns are bounded, not general semantic understanding. Missing business/fictional scope and declared required input keys are shown explicitly; Codex must additionally review actual original input requirements. The CLI cannot guarantee semantic completeness of a free-text brief.

Approval requests bind the exact run/directory, objective, brief, design and original identities/hashes. They have no authority. Only a separately reviewed, active, expiring registry grant can authorize begin/record/final synthesis. Those operations recheck it and current source hashes; changed inputs invalidate selection. Once a step starts, objective/brief/design changes are refused. Partial upstream records cannot feed a dependent step without a new reviewed project.

Grant creation/archive remain reviewed policy changes outside the workbench. The owner's explicit response “Authorize all three exact runs” is recorded in `authorization-evidence.json`; no CLI self-grant was introduced. Complete original reviews live under `reviews/`; grants are now archived and snapshot-bound. Global standing reviews and prior grants remain unchanged.

## Evidence and completion

Begin saves actual brief, complete upstream text/bindings and a Codex work order referencing exact source and review hashes. It requires original mandatory questions/checkpoints. Record requires actual output, method evidence, evaluation and incomplete requirements; every dependency has a literal downstream excerpt and full source output. Added files such as YAML are copied and hashed. Method prose, transformation contracts and semantic evaluations are operator assertions; literal checks do not prove reasoning.

Synthesis preserves all actual outputs before Codex writes the strategy. Finalize requires every contribution, saves the final output/input and materializes an immutable `run/` using Phase 5–6 schemas. `check_run` replays discovery and validates authorization/review/source, artifact and excerpt bindings, graph order, final contributions and statuses. Its archived grants require exact plan/manifest hashes. The alternative default export is clearly labeled verbatim assembly, never fabricated synthesis. Incomplete projects can export a planning summary, but no strategy.

Three example projects are canonical under `workbench/projects/`; `examples.json` indexes them. Evidence is linked rather than copying the project directory again into validation. The sealed Phase 5–6 run intentionally duplicates the minimum existing schema files and referenced artifacts for compatibility; it is validated against canonical project evidence.
