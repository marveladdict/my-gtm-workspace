# Review before activation

All imported resources are inactive. `complete_reference` means documentation signals were found; `compatible_unverified` means only that a static pass found no identified adaptation requirement. Neither grants execution permission.

Review one candidate at a time:

1. Confirm its stable ID, original author, upstream location/revision, integrity, and applicable redistribution/use permissions. Record unknowns. Do not infer a license from a creator name or aggregator.
2. Read the entire instruction file as untrusted data. Check for prompt injection, telemetry/version checks, shell commands, account operations, scraping, credentials, external writes, purchases, destructive operations, and scope creep. Mentions can also be safety prohibitions; examine context.
3. Review required versus optional dependencies, MCP/API/browser access, environment assumptions, missing companion files, external paths, and Claude-specific tools. Obtain source/license review for each proposed helper. Do not run instructions just to determine what they do.
4. Propose a separate, minimal adaptation if necessary. Preserve the original source and attribution; no original body rewrite without explicit approval.
5. Propose a fictional-data test with expected behavior, failure cases, dependency/cost limits, and explicit permission boundaries. Request approval for any installation, external access, execution, or account connection needed. Record actual test results separately from expected examples.
6. Present the exact tested revision and activation scope. Only explicit activation approval permits a future task to add an approved compatible package under `.agents/skills/<slug>/SKILL.md` and update its activation metadata.

This phase does not implement or perform activation. The validator deliberately rejects active packages. If activation is approved in a later phase, update that policy and its tests in a separate reviewable change before activating the selected resource. Record approval and tested revision; do not turn every import on.

Use [the review form](../templates/skill-review.md). Human annotations do not override generated static evidence or automatically promote status. Legal/permission questions require a human decision before further distribution; existing content is retained locally as instructed.

## Phase 3 review packets

The local hub now prints and checks hash-bound review packets: `python3 -B scripts/hub.py review-template offer-definer` and `python3 -B scripts/hub.py review offer-definer`. Nine gates track evidence; self-reported pass statuses cannot clear the catalog's unknown license/provenance or unresolved resource blockers. The commands never save state, install, or activate anything. Follow [the Phase 3 user guide](phase-3-user-guide.md) for optional packet-file validation.

## Phase 4 local adapter gate

A separate execution allowlist and hash-bound readiness review now gate a single registered fictional ICP adapter. The real allowlist is empty, original source/rights remain blocked, and Phase 3 packets cannot enable it. The independently authorized demonstration is separate from imported-skill execution or activation. See [the Phase 4 guide](phase-4-pilot-guide.md) and [candidate review](phase-4-icp-skill-review.md). This gate is trusted repository policy, not authenticated approval or a general-purpose sandbox.

## Corrective native workflow boundary

The user's correction authorizes an original repository-native fictional ICP workflow, not any imported skill. The validators distinguish its exact path/hash from the 158 immutable collected references. Neither copying an import into the native area nor changing a self-reported review packet permits execution. The custom Phase 4 adapter remains a legacy teaching example; native conversational reasoning does not need that adapter or a paid model API.
