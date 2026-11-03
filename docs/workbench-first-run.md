# Your first offline GTM project

## Start with a conversation

Open this repository in a fresh Codex chat and describe the fictional business and
the GTM result you want. For example: “Help me identify likely buyers, their pains
and an outbound approach for a fictional handoff SaaS. US software companies,
proposed $15,000/year, no paying customers. Offline drafts only.”

Codex reads the [operator guide](codex-workbench-operator.md), runs the existing
Workbench internally, explains its proposed methods and asks only for missing
information. You review the exact project authorization and later original-method
confirmations in chat. You do not need to execute the commands below or edit JSON.
To continue later, say “Resume my NorthstarFlow project.” Codex locates saved
projects and reconstructs context from committed records; a new chat has no
guaranteed memory of an earlier conversation.

Codex also uses a [short quality checklist](gtm-quality-checklist.md). Before you
approve a workflow, it explains which business decisions the available evidence
can support and which original quality bars may remain unmet. It asks only the
few missing questions that could change the recommendation. You may choose a
clearly hypothetical discovery draft; that does not make it ready for outreach.

## Your strategy brief

You can say: “Use the standard GTM Strategy Brief for my fictional business. Help
me decide who to target, why they might buy, why they might not, and what to learn
before a campaign.” Add the product, market, proposed price and evidence you have.
Codex reuses your answers, agrees the objective and achievable scope, and selects
only useful methods. You approve the exact request before original-method work;
Campaign Copywriting still needs its three separate confirmations.

Codex uses the [twelve-section template](../templates/gtm-strategy-brief.md) to write
the brief for you. It covers the recommendation, business, priority segment and
exclusions, buying roles, problem and alternatives, purchase rationale, commercial
uncertainties, signals, campaign hypotheses, next action, evidence and readiness.
It challenges whether the existing workflow already meets the need. “Do not pursue
this segment yet” can be a useful recommendation when the buying case is weak.

The brief distinguishes what you supplied, what the saved material supports,
assumptions, hypotheses and unknowns. Fictional inputs cannot establish real
customer results or market validation. Codex presents the recommendation directly
in chat and links the saved strategy and supporting outputs; you do not fill out
the template or operate Python. The current Workbench remains fictional/offline;
do not label real business data fictional. Nothing here authorizes real outreach.

If an incomplete method blocks the next step, you receive a progress report with
the actual output, missing evidence and proposed continuation, not an invented
completed strategy. The PARTIAL record and dependency remain intact. A separate
exploratory continuation may need its own review and exact authorization. When
you return, Codex can resume only from records and applicable authority that are
actually available; a conversation summary does not replace missing saved state.

Read the [beginner guide](../validation/phase-8-natural-language/beginner-guide.md)
for examples, deliverables and limits. The remaining sections are the operator's
command reference.

Run these commands from this repository. Python 3.10 or later is sufficient; there is nothing to install.

```bash
python3 -B scripts/workbench.py
python3 -B scripts/workbench.py start "Define an ICP and buyer personas for a fictional training business" --business "Invented training service for US industrial teams; proposed price 10000 dollars; no customers yet" --constraints "Offline drafts only" --fictional
```

The command prints a unique project ID, such as `p-...`, its directory, status and next action. Copy that ID in place of `PROJECT` below. This ID identifies one run; approval for another project will not transfer.

```bash
python3 -B scripts/workbench.py resume PROJECT
python3 -B scripts/workbench.py discover PROJECT
```

Discovery shows each method's contribution, selection reason, local scope, missing resources, complements and permission boundary. It uses the existing Hub engine. A contradictory request prints a clarification requirement and returns no recommendations. It only recognizes documented patterns, so read the objective yourself too.

The easiest way to proceed is to ask Codex in the same repository:

> Resume PROJECT using scripts/workbench.py. Review its request and discovery, ask only for missing inputs, and use add-step to prepare a justified dependency order. Save an approval-request. Do not apply an imported method until its exact run grant passes. Keep all original checkpoints and record actual artifacts.

You do not need to assemble JSON, move outputs between methods or install imported skills. Codex chooses and explains the design; Python checks discovery membership, ordering, required brief fields, current hashes and permissions. Planning is not execution.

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

`COMPLETED` describes the fictional text scope, not real market readiness. Same-model evaluations and hashes cannot establish faithful reasoning or commercial effectiveness. No cloud/API/account integration is included.

## If a command fails

Errors explain the missing artifact, excerpt, dependency or grant and return exit code 2 without a traceback. Use `resume PROJECT` and command `--help`. Do not edit trusted registry or evidence merely to clear an error. An expired/revoked grant needs a legitimate reviewed replacement. Corrupted evidence fails closed.

A `.lock` directory means another writer may be active. After an actual process crash, verify there is no writer, then preserve any `.pending-*`/unpublished revision for inspection before removing the empty lock. A crash after revision publication but before `CURRENT` replacement requires manual recovery; the CLI will not silently discard evidence. This is a single-machine filesystem workflow, not a concurrent database.

## Operator command reference

`start`, `list`, `resume`, `review`, `discover`, `clarify`, `info`, `add-step`, `plan`, `approval-request`, `authorize`, `begin`, `record`, `synthesis`, `finalize`, `report`, `export`, `validate`, `seal-run`. `--json` works before or after the command.

Codex can build a step without hand-written JSON:

```bash
python3 -B scripts/workbench.py add-step PROJECT icp --skill icp-definer --why "Prioritize company fit" --requires business --expects "Three to five scored hypotheses and two full cards" --handoff "Carry selected segment, filters and proof gaps into persona work"
python3 -B scripts/workbench.py add-step PROJECT persona --skill persona-definer --query "Define buyer personas" --why "Identify champion and approver" --after icp --expects "Scored role hypotheses and two persona cards" --handoff "Preserve ICP boundaries and unknown buying authority"
```

The additional query calls the same discovery engine. It cannot inject an unrelated method or bypass a contradictory objective.

## Phase 7.6: fewer setup calls and visible decisions

Use `overview PROJECT` to combine current status, next action, artifact locations,
permission state, explicit evidence gaps and existing skill discovery. It is read-only.
`resume` also shows readiness, pending decisions and actual output/export paths.
Software readiness does not verify method fidelity, customer proof or market results.
Unrecorded evidence stays UNKNOWN; external integrations are NOT_EXECUTED and
commercial effectiveness remains UNVERIFIED.

Codex can author one reviewable draft containing `queries` and `steps` (the same
fields as existing add-step designs), then submit it atomically:

```bash
python3 -B scripts/workbench.py prepare PROJECT --draft workflow-draft.json
python3 -B scripts/workbench.py approval-request PROJECT
```

`prepare` requires an empty design, runs the existing discovery/dependency checks,
and grants no authority. Review the request's exact source hashes and checklist.
The owner must explicitly approve the concrete request and specify an expiry;
a policy reviewer must still register the reviewed grant separately. A file saying
“approved” cannot authorize a run. Imported tools, external accounts, real data,
paid services and sends remain excluded. Revoked, expired and archived grants
cannot start new application. Archived grants validate historical evidence only.

After an authorized method begins, Codex records each actual question before
asking the owner. No response is inferred from the run grant:

```bash
python3 -B scripts/workbench.py checkpoint PROJECT copy --label "Subject/opener" --request "EXACT DECISION AND OPTIONS" --actor "Codex operator"
python3 -B scripts/workbench.py resume PROJECT
python3 -B scripts/workbench.py respond PROJECT cp-2 --hash REQUEST_SHA256 --response "EXACT OWNER RESPONSE" --actor "Owner via chat" --decision confirm
```

Use the ID and hash actually returned, rather than the example `cp-2`.
Each response is bound to the pending request, project, source and sequence.
New Copywriting runs require the original three confirmations in order:
direction, subject/opener, body structure. Other method gates must still be
identified and recorded by Codex after full-source review. Legacy runs report
NOT_RECORDED rather than inventing progress. Responses are operator-attributed
records, not authenticated user identities. A revise/block decision stops work;
preserve it and prepare a revised project rather than treating it as confirmation.

Explicit evidence annotations preserve the supplied statement and attribution:

```bash
python3 -B scripts/workbench.py evidence PROJECT --key campaign_baseline --status MISSING --note "No shipped baseline supplied" --actor "Owner via chat"
```

Allowed keys are `customer_proof`, `campaign_baseline`, `contact_population`.
Statuses are UNKNOWN, MISSING and SUPPLIED_UNVERIFIED; text is never promoted to
verified proof. Earlier annotations remain in immutable revisions.

To correct a factual assertion in a recorded output, retain the original and
append an attributed explanation:

```bash
python3 -B scripts/workbench.py correct PROJECT --artifact revisions/000010/output.md --hash ORIGINAL_SHA256 --original "80 characters" --corrected "82 characters" --explanation "Recounted the actual saved text" --actor "Codex operator"
```

Use the actual output path/hash from `overview`. Corrections annotate recorded
outputs only; they cannot edit scope, authority, design, inputs or previous
checkpoints. The erroneous excerpt must exist. Duplicate corrections are refused.
Reports and new exports include amendments; old artifacts/exports remain unchanged.
Affected downstream steps and finalization stop for review. This conservative
version requires a new reviewed project for affected assumptions; it has no
in-place correction acceptance or reauthorization shortcut. An old final strategy
remains historical and must be read alongside the correction in the new summary.

Discovery is bounded rule-based retrieval. New plans use version 2; historical
plans without a version replay version 1, retaining the original exact comparisons.
Neither version authorizes applying a recommended method.
