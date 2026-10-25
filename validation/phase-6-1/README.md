# Phase6.1 — targeted reliability remediation

Read the [report](report.md),[root causes and implementation](root-causes.md),and [versioned historical-validation design](historical-validation.md). All results use local Python standard-library tools and explicitly fictional inputs. No imported code,third-party package,paid API,real prospect data or external GTM operation was used.

## Reproduce checks

From repository root:

```bash
python3 -B -m unittest discover -s tests -v
python3 -B scripts/hub.py validate --json
python3 -B scripts/catalog.py validate
python3 -B scripts/history.py
python3 -B experiments/phase-5-multi-skill/validation/check_evidence.py
python3 -B validation/phase-6-scale/scripts/check_evidence.py
python3 -B validation/phase-6-1/scripts/check_evidence.py
python3 -B validation/phase-6-1/scripts/evaluate.py replay
python3 -B validation/phase-6-1/scripts/legacy_replay.py
```

The history command reports PARTIAL overall:historical reproducibility PASS,current-code compatibility PARTIAL. Exit0means the requested audit completed without an integrity failure;read the named statuses. It does not replace the current unit/evidence suites. Missing pinned commits report BLOCKED/exit2;tampering reports FAIL/exit1. A full Git clone needs the pinned history;no network is attempted by the validator.

Capture JSON output in memory or outside the repository before saving it;catalog validation scans JSON and will correctly reject unfinished redirects. Test cases are frozen in `fixtures/`,with checksums in `fixtures/freeze.json`. `before.json`,`after.json`,`final.json`,and`summary.json` contain actual CLI responses and comparison metrics. `legacy120.json` replays the original120cases into this new tree,never overwriting Phase6 evidence.

## Actual applications

| Fictional scenario | Original methods | Result |
| --- | --- | --- |
| [ElmSpire](applications/run-1/strategy.md) | Persona Insights Analysis→Pain Identifier | PASS,text scope |
| [ReefStencil](applications/run-2/strategy.md) | Campaign Angle Finder→Experiment Design | PASS,planning scope |
| [CedarArc](applications/run-3/strategy.md) | Offer Definer→Value Proposition Lister→Cold Call Scripts | PARTIAL,missing customer proof in call step4 |
| [NorthLoom](applications/run-4/strategy.md) | LinkedIn Outbound Angle→LinkedIn Sequence | PASS,drafts only |
| [FlintHarbor](applications/run-5/strategy.md) | Outbound Analyst→Email Metrics Benchmarks | PASS,diagnostic scope |
| [SableDock](applications/run-6/strategy.md) | RevOps→Closed-Loop Analytics Upgrade | PASS,paper spec/readback |

Thirteen distinct originals were applied;12completed the reviewed text deliverable and1was partial. There are8actual skill-to-skill handoffs and13final contributions. The validation checker uses a trusted minimum2for these two/three-method scenarios;existing Phase5/6minimum4is unchanged. Original full instructions were read in the current conversation;source hashes,reviews,briefs,discovery-backed plans,inputs,outputs,records and evaluations are saved per run. One exact-name discovery query selects the known value-inventory complement;other decomposition queries use natural language. No fake second selector was added.

Codex authored the substantive outputs. `scripts/application_evidence.py` only saves exact inputs,hashes artifacts and binds authored outputs. New Phase6.1grants were checked per stage and archived after completion;historical Phase5/6grants were not inherited. Active snapshots in run directories are audit copies,not authority. Do not rerun the completed model workflows via these archived grants.

The eight-dimension rubric and brief/design hashes were frozen in `applications/frozen-designs.json` before outputs. Separate post-production scores are in each `evaluation.json` and`results/quality.json`. They are same-model assessments,not independent or market validation. Do not equate structural PASS with proven GTM effectiveness.
