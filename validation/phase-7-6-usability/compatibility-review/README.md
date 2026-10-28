# Targeted Phase 5 / Phase 7.5 compatibility review

**No behavioral regression was found in the reviewed frozen cases and saved
SignalHarbor workflow.** The failures have different causes and are now reported
separately from exact historical reproducibility. HarborMint was not rerun and
its archived grant was not changed.

| Check | Before | After | Finding |
|---|---|---|---|
| Original Phase 5 checker, current code | FAIL | PASS | New version-label metadata only; frozen statuses and semantic retrieval/design were identical |
| Original Phase 7.5 checker, current code | FAIL | FAIL, intentionally retained | Exact old software pins and old closed-world registry membership do not describe current code/policy |
| Both original checkers, exact historical snapshot | PASS | PASS | Original code, fixtures, policy, hashes, assertions and results reproduced unchanged |
| Explicit current version-aware review | Not available | PASS | Exact evidence/provenance checks plus current-code behavior; no historical assertion rewritten |

## Phase 5: root cause and narrow change

All three frozen robustness cases have the same status before/after: review_required,
needs_information and blocked. Their normalized retrieval, scores, reasons, skill
selection, design and missing-input fields are identical. The **only** difference
was `/discovery_version`, absent in historical output and `2` in current output.
See [the exact field-level comparison](phase5-analysis.json).

`retrieval_snapshot` now validates supported version labels and excludes the label
from semantic comparison, alongside the pre-existing mutable permission exclusions.
This changes no fixture or saved plan. Replay still selects the specified version;
serialized plan bytes remain checked against archived authorization hashes. Tests
prove unknown/boolean versions fail, plan-version edits still invalidate archived
bindings, and genuine ranking/source/reason or companion differences are not erased.
The unchanged Phase 5 checker now passes on current code.

## Phase 7.5: root cause and explicit version-aware validation

The first failed assertion compares protected files against old exact hashes. Four
software files intentionally differ: hub/discovery.py, hub/engine.py,
hub/multi_skill.py and hub/workbench.py. Imported sources, catalog, native files,
standing reviews and historical evidence do not differ. A later assertion also
expects no registry entries beyond that historical period; the separately approved
archived HarborMint grant is an intentional additional entry. None of the earlier
grants was changed. [Exact pin and registry comparison](phase75-analysis.json).

The original checker is preserved unchanged and still rejects a current checkout.
No runtime hash substitution, expectation projection, assertion removal or edited
baseline is used to make it pass. Instead `scripts/compatibility.py` reports:

1. **Historical reproducibility:** run both original pinned checkers with the exact
   original software/policy/evidence at commit
   `4124294954af240772fc0147343f69fa17e7166e`. This checks old content/format/approval,
   serialization, archive and other historical assertions as originally written.
2. **Preservation/provenance:** compare the complete original Phase 5/7.5 evidence
   and SignalHarbor project path coverage/bytes against pinned Git objects. Retain
   every original baseline pin except four explicitly declared, exact before/after
   software changes. Preserve all earlier grants and allow only the exact digest
   of the already reviewed, archived HarborMint addition. This is not a general
   permission to accept code or registry drift.
3. **Current-code behavior:** run the unchanged Phase 5 checker against current code;
   validate SignalHarbor's current saved state, seven records, 14 handoffs, seven
   final contributions, PARTIAL experiment and archived denial of new application.
   Static byte identity cannot replace these current behavioral checks.

The profile `hub/compatibility-profiles.json` is reviewed validation metadata, not
an authorization. Unsupported changes fail closed. `--current-only` is an explicit
short diagnostic and reports CURRENT_ONLY / historical NOT_RUN, not a reproduction
pass. [Usage and design](../../../docs/historical-compatibility.md).

## Verification and preserved boundaries

**254 tests pass**, including 18 new focused tests. Negative tests cover changed
historical data and checker files, extra/missing inventory entries, original source
changes, unexpected software changes, altered/removed old grants, changed/additional
new grants, symlinks, unavailable historical commits and a simulated current handoff
regression. All tampering is confined to temporary test fixtures. No actual grant
or project was changed by those tests.

Relevant current results: Hub, catalog, Phase 5, Phase 6, Phase 6.1, Phase 7 and the
new compatibility controller pass. The legacy historical controller remains historical
PASS / current PARTIAL as before. The one remaining required raw-checker failure is
Phase 7.5's intentionally retained old pin assertion on current code; it is not an
unresolved observed behavior regression. If an external pipeline still runs only
that old raw command against a new checkout, it will remain red; use the explicit
version-aware report for current compatibility, and retain snapshot reproduction
for the old assertion. No merge was performed.

All **1,074 protected before-inventory files** remain byte-identical, including all
158 imported sources, frozen Phase 5 evidence, Phase 7.5 evidence/projects, the saved
HarborMint workflow and authorization registry. The original checker hashes and
historical baselines were not modified. Earlier milestone reports continue to
contain the failures observed at their own time. No fake historical success replaces
them. [Preservation evidence](preservation-after.json).

[Before results](before.json), [focused tests](focused.stderr),
[final validation receipts](checks/results.json) and
[full version-aware report](checks/compatibility.stdout) preserve commands and outcomes.
The initial development report records a self-reading output-file issue from redirecting
JSON into a file while the catalog scans repository JSON; subsequent captures use
completed subprocess output. This did not change historical artifacts or expectations.

This is bounded structural and behavioral compatibility, not universal semantic
accuracy, independent GTM QA, market validation, or authority to apply a method.
No Workbench rebuild, new business run, archived-authorization change, send or merge.
