# Operator quality finalization: discovery context and reproducibility

The operator now distinguishes a profile's usefulness for exploratory learning
from verified contact population, original-method completion and prospecting
readiness. An original method that permits hypotheses can use a defined provisional
company profile in a separately reviewed discovery scope. Missing population stays
UNVERIFIED. An old PARTIAL record never becomes PASS to unblock a consumer, and
declared PASS dependencies remain enforced.

The [operator guide](../../docs/codex-workbench-operator.md) and
[application reference](../../docs/gtm-output-quality.md) explain the supported
path: preserve the old record/graph; separately review and independently authorize
any standalone continuation; disclose full contextual text, provenance, status and
unmet requirements. Old grants do not transfer. A new result may itself be PARTIAL.
Required inputs/resources and mandatory confirmations remain gates. Exploratory
output is not permission or readiness for real prospecting or campaign execution.

## What the local exercises established

The local ICP exercise stopped with a PARTIAL output. A separately approved,
Persona-only continuation then produced provisional role hypotheses and persona
cards while retaining the incomplete ICP as disclosed context. The Persona result
also remained PARTIAL because contact population was unverified. The original
project and record were not promoted, restarted or altered.

The useful distinction was between a possible task owner, workflow evaluator and
conditional sponsor, with questions that could invalidate those hypotheses.
Buyer authority, pains, benefits, willingness to pay and the unresolved task beyond
an incumbent workflow remained unverified. The usefulness judgment was by the same
Codex author. No independent reviewer, customer response, controlled comparison or
commercial improvement was measured. No full eight-method quality comparison or
campaign was completed. The earlier strategy/copy scores are not changed.

This report publishes that limited finding, not a project export or hidden copy of
internal records. The actual local project histories, outputs, owner approvals,
source-use reviews, grants, raw inventories and validation receipts are excluded.
The completed local RenewalDesk work cannot be resumed or independently revalidated
from the published branch alone. The conversational operator still supports new
fictional projects and projects whose required state and authority are actually
present; it must not invent missing history or reconstruct it from a summary.

## Focused regression coverage

[discovery-context-cases.json](discovery-context-cases.json) fixes five synthetic
scenarios with expected decision, original requirement, failure condition and
necessary explanation. [test_discovery_context.py](../../tests/test_discovery_context.py)
contains eight executable boundary regressions:

| Case | Software behavior checked |
|---|---|
| D01 | A provisional profile can enter Persona-only planning without fabricated population or implicit authority |
| D02 | A declared Persona dependency still rejects a PARTIAL ICP without changing its saved graph/history |
| D03 | A different exact grant permits disclosed context in a separate one-step scope; the parent remains unchanged |
| D04 | Accepting context does not verify population; a provisional record can retain PARTIAL status |
| D05 | Missing/caller-claimed authority, cross-project grant reuse, relabeling and record tampering are rejected |

The temporary policies, grants, projects and tiny record strings are explicitly
software-test fixtures. They are not actual owner decisions, new GTM experiments
or applications of imported methods. These tests exercise existing controls and
input preservation; they do not evaluate model-generated personas, prove Codex
will follow the prose, or measure commercial quality. The original 12 decision
scenarios and eight evidence-boundary tests remain unchanged.

During test authoring, one new assertion initially expected a later input-binding
error. The existing directory-scope guard rejected cross-project grant reuse first.
The assertion was corrected to require that actual rejection; no runtime, existing
test, historical evidence or authorization control was weakened. Final observed
test counts and command results are reported in the PR description.

## Compatibility investigation and scope decision

The complete local workspace retains compatibility-policy failures and a frozen
protected-file mismatch. These results are reported separately from checks of the
published commit. Detailed investigation of unpublished authorization material is
not included in this report or the PR description; it remains local.

No compatibility update is included in this finalization. The existing
[version-aware procedure](../../docs/historical-compatibility.md) requires exact
declared evolution and preserves original evidence. There is no wildcard, optional
exception, automatic future authorization, profile change, registry edit or
compatibility-code change. Local failures are neither suppressed nor presented as
passes. The published commit is checked independently using only its tracked files
and the Git objects required for the original historical snapshots.

These are distinct claims:

| Scope | Meaning |
|---|---|
| Complete local workspace | Results depend on unpublished workspace material. Report its unit and compatibility failures unchanged; project integrity is a separate check |
| Actual published PR commit | Contains only published tracked files and the published registry; validate from a clean archive of that exact commit, without private state |
| Historical exact snapshot | Existing framework runs the unchanged original checkers against their pinned Git snapshot; no new source application or historical rewrite |
| Current-code compatibility | Existing framework checks current code against the unchanged old records and denies new use of archived grants; this does not imply commercial validity |

The overall compatibility command stops at provenance if the registry check fails.
Do not label its later reproduction/current-behavior stages PASS when they were not
reached. A separately invoked exact-snapshot check must be identified separately.
The actual published-commit results and the local results belong side by side in
the final PR validation report; the old 260/262 local and earlier 262/262 published
results are historical milestones, not today's counts.

## Reproduce from the published PR branch

Use only its tracked files and available Git history. An archive-only snapshot also
needs read access to the repository's pinned Git objects for historical checks;
the tests never need the private RenewalDesk projects or grants.

```bash
python3 -B -m unittest discover -s tests -p test_discovery_context.py -v
python3 -B -m unittest discover -s tests -v
python3 -B scripts/hub.py validate
python3 -B scripts/catalog.py validate
python3 -B scripts/compatibility.py
python3 -B scripts/compatibility.py --current-only
python3 -B -m unittest discover -s validation/phase-8-natural-language -p test_evidence.py -v
python3 -B validation/phase-8-natural-language/check_evidence.py
python3 -B validation/operator-quality/check_evaluation.py
```

The last checker validates the original frozen decision evidence and reporting
boundaries only. It is not a Persona-quality or campaign-performance test. Existing
old exact software-pin checkers may reject later current code; the version-aware
report distinguishes that from exact historical reproduction.

## Publication and preservation

This finalization changes only these six public files:

- `docs/codex-workbench-operator.md`
- `docs/gtm-output-quality.md`
- `tests/test_discovery_context.py`
- `validation/operator-quality/discovery-context-cases.json`
- `validation/operator-quality/finalization-review.md`
- `validation/operator-quality/README.md`

The original imports (all 158), catalog, runtime, dependency checks, authorization
controls, compatibility profile, registry and historical evidence are unchanged by
this finalization. Original local project histories and previous failed receipts
remain intact. Nothing private is staged or published. PR #15 is updated, not
replaced, and must remain unmerged pending the owner's decision.

The source-quality and evidence gaps remain: unverified population, authority,
pain, differentiation and financial benefits; source requirements can conflict
with available evidence. The clarification supports a more honest discovery
scope, not a claim of improved commercial GTM performance.
