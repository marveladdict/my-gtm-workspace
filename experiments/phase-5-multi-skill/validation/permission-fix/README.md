# Final Phase 5 permission correction

PR #7, branch `phase-5-multi-skill-workflows`. Starting commit `e9857c28b331573c19ff442e699e0dd933f6713f`; reviewed PR base `84176b8b691b290fa32db3512d43a025c2d070df`. This correction changes authorization checks and evidence validation, not GTM outputs, original skills or discovery ranking. No skill was reapplied and no fictional or functional-validation scenario was repeated.

## Audit and restored standing permission

[Approval audit](approval-audit.json) identifies all six approval-record changes introduced by Phase 5:

| Original skill | Before Phase 5 | Initial PR #7 change | Correction |
| --- | --- | --- | --- |
| icp-definer | Approved under the existing Phase 4 policy | Replaced review/authorization/date metadata with Phase 5-only metadata | Restored the exact pre-existing decision and metadata |
| persona-definer | review_required | New global approved decision for the two cases | Global decision restored to review_required |
| offer-definer | review_required | New global approved decision for the two cases | Global decision restored to review_required |
| trigger-finder | review_required | New global approved decision for the two cases | Global decision restored to review_required |
| campaign-angle-finder | review_required | New global approved decision for the two cases | Global decision restored to review_required |
| experiment-design | review_required | New global approved decision for the two cases | Global decision restored to review_required |

`hub/skill-use-reviews.json` is restored **byte-for-byte** to the PR base, including formatting and unrelated notes. Existing direct fictional ICP use works as before; the five Phase 5-only skills fail the global instruction-application check. The current-use roster therefore contains one legitimate pre-existing standing approval, not six Phase 5 approvals.

## Enforced model

`hub/workflow-authorizations.json` is a separate reviewed policy registry. It has two archived grants and zero active grants. Each scenario's added `authorization.json` identifies its registered run; the receipt itself has no authority. The original six instruction reviews, nine application records, inputs, outputs, plans and run manifests remain unchanged historical evidence.

`require_run_capability` distinguishes `instruction_application` from `historical_validation`. An archive permits only the latter and is bound to its original plan/manifest, run ID, objective/brief/design, review-evidence file, exact skill identities and source/review hashes. It cannot make `workflow-plan` ready, even when explicitly borrowed with the old run's identity. Read-only audit copies may validate the same past evidence without gaining instruction-use permission.

A new workflow needs a new recorded applicable authorization and full-text review for that run, an active registry entry with a future timezone-aware expiry, and the matching run ID/directory, objective, brief, design and source/review hashes. Missing authorization yields `review_required`; a supplied forged, stale, mismatched, revoked or out-of-scope grant yields `blocked`/a permission error. Even the standing ICP permission does not substitute for a workflow grant. Current technical completeness and explicit safety blockers still apply. No grant authorizes imported code, services, sends or CRM changes.

`workflow-check` validates the archived grant and its original review evidence rather than requiring a currently global approval. It replays discovery using pinned historical review metadata and compares retrieval/design independently of current permission displays. Original robustness logs also remain intact; retrieval and expected current blocker status are checked without demanding that historical permission-display fields equal today's policy.

Registry changes require a reviewed, applicable owner instruction, just like changes to permission-checking code. The CLI cannot generate/activate a grant from a brief, design or saved `approved` flag. The positive authorization tests use isolated temporary policy/review fixtures; they create no active repository grant and run no skill.

## Preservation and verification

[Starting integrity](starting-integrity.json) binds every pre-existing file in both scenario directories, all158 original skills, catalog and native-discovery area, and the expected global-overlay byte hash. The updated evidence checker verifies those bindings on every check. The nine actual applications,13 skill handoffs and nine final contributions remain intact. Final verification: **140/140 unittests PASS** (119 existing +21 new authorization tests), hub/catalog validation PASS, standalone catalog validation PASS, and Phase 5 evidence validation PASS. The original nine applications,13 handoffs and nine final contributions all validate. See [exact commands/results](test-results.json), [full test log](unittest.txt), [hub validation](hub-validation.json), [catalog validation](catalog-validation.txt), [evidence validation](evidence-check.json) and [preservation check](preservation.json).

Run from repository root:

```bash
python3 -B scripts/hub.py validate --json
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
python3 -B experiments/phase-5-multi-skill/validation/check_evidence.py
```

Write captured JSON results only after each command completes; the catalog validator scans all repository JSON and would reject an empty redirection target during its own run.

## Limits

This is enforced repository policy, not an OS sandbox or signed identity/approval service. Someone able to rewrite trusted code/policy can change authorization rules; ordinary input/evidence files cannot self-authorize. Full-text-read statements and GTM quality remain review evidence, not independently authenticated observations. Semantic evaluations remain same-model; no commercial effectiveness or live integration readiness is established. These limits do not permit historical approvals to authorize a new workflow through the provided code/CLI.

PR #7 remains for review only. No merge is authorized or performed.
