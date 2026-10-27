# Your first offline GTM project

Run these commands from this repository. Python 3.10 or later is sufficient; there is nothing to install.

```bash
python3 -B scripts/workbench.py
python3 -B scripts/workbench.py start "Define an ICP and buyer personas for a fictional training business" --business "Invented training service for US industrial teams; proposed price 10000 dollars; no customers yet" --constraints "Offline drafts only" --fictional
```

The command prints a unique project ID, such as `p-...`, its directory, status and next action. Copy that ID in place of `PROJECT` below. This ID identifies one run; approval for another project will not transfer.

```bash
python3 -B scripts/workbench.py overview PROJECT
```

`overview` combines saved status, next action, real Hub recommendations, pending decisions, authorization, evidence declarations and actual output/export paths. `resume` remains a compact status-only view; `discover` remains available for focused queries. Discovery shows each method's contribution, selection reason, local scope, missing resources, complements and permission boundary. It uses the existing Hub engine. A contradictory request prints a clarification requirement and returns no recommendations. It only recognizes documented patterns, so read the objective yourself too.

The easiest way to proceed is to ask Codex in the same repository:

> Resume PROJECT using scripts/workbench.py. Review its request and discovery, ask only for missing inputs, and prepare a reviewable workflow draft with justified dependencies. Use setup once, then save an approval-request. Do not apply an imported method until its exact run grant passes. Keep all original checkpoints and record actual artifacts.

Codex can author the draft; you do not need to assemble JSON, move outputs between methods or install imported skills. Codex chooses and explains the design; Python checks discovery membership, ordering, required brief fields, current hashes and permissions. Planning is not execution.

## Prepare the whole design once

After reviewing the recommendations, ask Codex to save a local `workflow_draft_not_authority` JSON file. Review its skill choices, dependencies, expected outputs and handoff contracts before setup:

```bash
python3 -B scripts/workbench.py setup PROJECT --draft workflow-draft.json
python3 -B scripts/workbench.py approval-request PROJECT
```

These are the only two planning edits needed after start. `overview` is read-only. Setup validates membership through the existing Hub discovery and checks the dependency graph, then saves the draft and plan in one immutable revision. It does not select methods autonomously, apply a method or grant permission. A complete, real six-step example is [HarborMint's draft](../validation/phase-7-6-usability/demo/workflow-draft.json); it is a proposal, not approved authority.

The draft accepts `schema_version: 1`, `kind: "workflow_draft_not_authority"`, `queries`, `steps` and `evidence` only. Each step has `id`, `skill`, `reason`, `depends_on`, `requires`, `expects`, `handoff_contract` and optional ordered `checkpoints` containing `id`/`label` pairs. The known exact Campaign Copywriting source automatically retains its three required checkpoint definitions. Definitions never count as answers. Other originals still need full-text review for requirements beyond this metadata.

Evidence declarations have an explicit `status` (`UNKNOWN`, `MISSING`, `SUPPLIED_UNVERIFIED` or `NOT_APPLICABLE`) and a `note`. For example, `"campaign_baseline": {"status": "MISSING", "note": "No baseline supplied"}`. Business prose is not parsed into evidence facts. Undeclared proof, baseline, contact population and product compatibility show UNKNOWN. Neither a supplied assertion nor a software PASS verifies it. Approval/state/grant fields are rejected. Setup freezes after work begins; older saved projects retain their original identities and the existing add-step path.

## Supplying an answer or clarification

```bash
python3 -B scripts/workbench.py info PROJECT --key pricing --value "10000 dollars per year, untested"
python3 -B scripts/workbench.py clarify PROJECT "Define an ICP and buyer personas; produce drafts only"
python3 -B scripts/workbench.py plan PROJECT
```

Before a method starts, input/design changes invalidate a selected grant. After work starts, inputs and design are frozen: create a new project for changed requirements. Do not replace saved evidence.

## Approval is a separate checkpoint

```bash
python3 -B scripts/workbench.py approval-request PROJECT
```

This saves the exact objective/brief/design hashes and selected original file hashes, plus the permitted operation and exclusions. It **does not approve anything**. Expected status is `AWAITING_AUTHORIZATION` unless missing information or a resource blocks the plan.

The owner/policy reviewer must approve that concrete request, review every full original, save per-run reviews and register an expiring grant using the existing [authorization procedure](skill-review-and-activation.md#multi-skill-run-authorization). No workbench command creates or edits grants. An `approved` brief field, skill's standing permission or grant ID from another run cannot substitute.

Once the matching reviewed grant exists:

```bash
python3 -B scripts/workbench.py authorize PROJECT --id REGISTERED-GRANT-ID
python3 -B scripts/workbench.py begin PROJECT icp
```

`begin` returns saved input and `CODEX.md` paths. Give those to Codex. It must read the full exact original and actual inputs, follow mandatory questions/checkpoints, and author the output in the named project inbox. The CLI invokes no model and executes no imported tools. If a requirement cannot be met, record the limit or stop.

## Preserve each original confirmation separately

An active run grant permits the agreed method scope. It does not answer its mandatory questions. When an authorized Campaign Copywriting step has begun, Codex presents the actual options and records the request:

```bash
python3 -B scripts/workbench.py checkpoint PROJECT copy direction --request "THE EXACT REVIEWABLE QUESTION AND OPTIONS" --by "Codex"
python3 -B scripts/workbench.py overview PROJECT
```

The result names the pending decision and saved request hash. Stop for the owner's actual response. Then transcribe it exactly, with its distinct conversation reference:

```bash
python3 -B scripts/workbench.py answer PROJECT copy direction --request-hash EXACT_REQUEST_SHA256 --decision approved --response "EXACT OWNER RESPONSE" --by "Owner, transcribed by Codex" --evidence-id DISTINCT_MESSAGE_REFERENCE
```

Repeat separately for `subject-opening` and `body`, in that order, using new questions and responses. A response cannot be replayed for another checkpoint. Rejection preserves both files; an explicitly revised request may use `checkpoint ... --retry`. `record` refuses until all required decisions are approved. The operator transcribes evidence; this is not identity authentication or a substitute for the trusted run registry. Legacy projects with no checkpoint metadata show UNKNOWN_NOT_RECORDED, even if a separate historical conversation contains decisions.

## Recording and finding real outputs

After Codex writes `inbox/icp/output.md`, it records the actual application with an evaluation and literal evidence excerpts. For example:

```bash
python3 -B scripts/workbench.py record PROJECT icp --evaluation "Same-model review; assumptions remain unverified" --method "Scored hypotheses::EXACT TEXT FROM OUTPUT"
python3 -B scripts/workbench.py resume PROJECT
```

Subsequent `begin` commands preserve complete actual upstream outputs automatically. `record` requires `--uses PRODUCER::EXACT-DOWNSTREAM-EXCERPT` for every dependency. `--artifact experiment.yaml` preserves an additional file from that step inbox. Use `--status PARTIAL --incomplete "Specific missing requirement"` when needed; a partial producer cannot silently feed another step.

When all planned methods have actual records:

```bash
python3 -B scripts/workbench.py synthesis PROJECT
# Ask Codex to read the saved synthesis input and write inbox/final/strategy.md.
python3 -B scripts/workbench.py finalize PROJECT --synthesis --uses icp::EXACT-FINAL-EXCERPT --uses persona::EXACT-FINAL-EXCERPT
python3 -B scripts/workbench.py validate PROJECT
python3 -B scripts/workbench.py resume PROJECT
```

Supply a contribution for **every** step in your plan; the two above are just an example. `finalize` also seals a Phase 5–6-compatible run and checks it. Without `--synthesis`, it exports a clearly labeled verbatim collection of actual method outputs, not a model-authored synthesis. Without all step records, it refuses to create a strategy.

Read `deliverables/export-NNNNNN/strategy.md`, `summary.md`, `source-methods.json` and `supporting/` in the project directory. Every export is immutable and hashed. Exporting a planning summary creates no strategy. The latest export directory is in saved state; existing exports stay reviewable.

```bash
python3 -B scripts/workbench.py report PROJECT
python3 -B scripts/workbench.py export PROJECT
python3 -B scripts/workbench.py list
```

Close your terminal and run `resume PROJECT` later. State, inputs, records and hashes persist; `resume` does not apply skills or refresh authority. A reviewer should archive a completed grant with the sealed run's plan/manifest hashes. Archived grants validate historical evidence but never start new work.

## Correct an assertion without rewriting history

Use a recorded output's exact relative path and SHA-256 from `overview PROJECT --json`. An annotation records a counting/label error, its unique literal original excerpt, the correction, reason and attribution:

```bash
python3 -B scripts/workbench.py correct PROJECT offer length-note --artifact revisions/000010/output.md --sha256 EXACT_ORIGINAL_SHA256 --original "EXACT WRONG ASSERTION" --corrected "CORRECTED INFORMATION" --reason "Explain the verified error" --by "Reviewer"
```

The path above is only an example. The command accepts actual generated text outputs/supporting files from that step, never scope/design/input/grant/confirmation files. The original bytes remain unchanged. The correction is a separate hashed revision, appears in reports/exports and travels into downstream inputs and synthesis. Downstream recording requires `--ack-correction length-note`. Already-started consumers are flagged for review; their original input snapshots stay intact.

If corrected information changes an assumption a downstream method relies on, add `--kind assumption`. Affected new operations/finalization stop and require a fresh reviewed, authorized project; the amendment cannot expand approved scope. The CLI cannot decide semantic relevance for you: choose the kind honestly. A postfinalization annotation supplements the record and future exports; the old sealed run/export stays as originally finalized. It is not retroactively corrected.

## Reading the status

| Status | Meaning / next step |
|---|---|
| PLANNED | Choose and explain discovery candidates; no method has run |
| NEEDS_INFORMATION | Supply missing information or resolve contradictions |
| AWAITING_AUTHORIZATION | Review/register the exact run grant |
| READY_FOR_CODEX | Current registry checks pass; Codex still must apply methods |
| IN_PROGRESS | Saved inputs and some application work exist |
| COMPLETED | All planned recorded outputs PASS and a final deliverable exists |
| PARTIAL | Final output exists with explicit incomplete requirements |
| BLOCKED | Scope/resource/grant or recorded blocker prevents progress |
| FAILED | A recorded failure or corrupt project needs inspection |

The separate readiness fields answer different questions: software shows whether a current authorized operation can proceed; method shows declared inputs/checkpoints only, with unreviewed original requirements explicit; evidence shows operator declarations or UNKNOWN; commercial effectiveness remains UNVERIFIED. External integrations say NOT_EXECUTED_BY_WORKBENCH. None of these establishes readiness to send.

`authorization PROJECT` explains exact sources/hashes, project, expiry, exclusions and separate decisions. ACTIVE alone is not proof that a mismatched plan passes: inspect `currently_usable` and rejection reasons in JSON. Expired/revoked/archived grants deny new application; archived records can still validate historically. No command creates or archives grants.

`COMPLETED` describes the fictional text scope, not real market readiness. Same-model evaluations and hashes cannot establish faithful reasoning or commercial effectiveness. No cloud/API/account integration is included.

## If a command fails

Errors explain the missing artifact, excerpt, dependency or grant and return exit code 2 without a traceback. Use `resume PROJECT` and command `--help`. Do not edit trusted registry or evidence merely to clear an error. An expired/revoked grant needs a legitimate reviewed replacement. Corrupted evidence fails closed.

A `.lock` directory means another writer may be active. After an actual process crash, verify there is no writer, then preserve any `.pending-*`/unpublished revision for inspection before removing the empty lock. A crash after revision publication but before `CURRENT` replacement requires manual recovery; the CLI will not silently discard evidence. This is a single-machine filesystem workflow, not a concurrent database.

## Operator command reference

`start`, `list`, `overview`, `setup`, `authorization`, `checkpoint`, `answer`, `correct`, `resume`, `review`, `discover`, `clarify`, `info`, `add-step`, `plan`, `approval-request`, `authorize`, `begin`, `record`, `synthesis`, `finalize`, `report`, `export`, `validate`, `seal-run`. `--json` works before or after the command.

Codex can build a step without hand-written JSON:

```bash
python3 -B scripts/workbench.py add-step PROJECT icp --skill icp-definer --why "Prioritize company fit" --requires business --expects "Three to five scored hypotheses and two full cards" --handoff "Carry selected segment, filters and proof gaps into persona work"
python3 -B scripts/workbench.py add-step PROJECT persona --skill persona-definer --query "Define buyer personas" --why "Identify champion and approver" --after icp --expects "Scored role hypotheses and two persona cards" --handoff "Preserve ICP boundaries and unknown buying authority"
```

The additional query calls the same discovery engine. It cannot inject an unrelated method or bypass a contradictory objective.
