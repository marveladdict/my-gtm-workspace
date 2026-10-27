# User journey and usability review

This is a developer/same-model walkthrough, not an independent non-engineer user study.

The three fictional scenarios were entered with actual CLI subprocesses, using objective, business and constraints strings. No project metadata JSON was hand-assembled. Discovery returned real Hub candidates; Codex used simple add-step commands to select differing orders. Approval packets, grant verification, begin, record, synthesis, finalize, validate and fresh-process resume were exercised. Full original Markdown application was performed by Codex, not a script that filled a strategy template.

| User task | Observed behavior |
|---|---|
| Start in one command | Plain-English start prints random ID, directory, state and next action |
| Understand skills | discover shows contribution, ranking reason, scope, missing resources and complements |
| See missing information | review/resume shows required brief keys and contradiction explanations |
| Understand blocked work | reports distinguish required/unknown/expired grants, resource scope and unmet inputs |
| Avoid JSON/internal files | Codex uses add-step/info; ordinary users can ask Codex to operate their saved ID |
| Preserve handoffs | begin copies actual upstream outputs; record checks each downstream use |
| Find deliverables | project deliverables/export-NNNNNN contains strategy, summary, methods and supporting files |
| Resume after terminal closure | a new CLI process reloads saved state and verifies artifact history |
| Tell whether work happened | planned steps show no execution; records and final summary explicitly identify submitted Codex work and limits |

Changes prompted by walkthrough/tests:

- Missing business/fictional scope gets a next action rather than an unexplained empty plan.
- Constraints participate in conflict review, preventing decomposition from hiding a contradictory request.
- `--json` works on either side of a command; no-argument launch prints copyable first-step help.
- Error messages identify missing artifacts/excerpts and return 2 without traceback. One initial recording attempt correctly rejected a capitalization mismatch in a literal excerpt; the correct output text was used without changing the actual artifact.
- Exports are versioned so an early planning report cannot prevent a final deliverable. All prior export hashes remain checked.
- Codex final synthesis and additional YAML files are supported directly; users need not copy intermediate results between methods.
- Partial evidence must be explained and cannot be presented as PASS. Dependencies refuse partial producers.

Remaining friction: Codex/policy reviewer must prepare the design and exact grants; long record flags are operator work. The first-time guide gives ordinary users a short Codex instruction instead of requiring those internals. Grant identity is repository policy rather than authenticated identity; semantic checkpoint compliance still requires review. Hard-crash recovery requires filesystem inspection. No live customer experiment, user study or commercial outcome was tested.
