# Historical checkers and current-code compatibility

Run the targeted Phase 5 / Phase 7.5 review with:

```bash
python3 -B scripts/compatibility.py
```

It reports three separate facts: exact historical reproducibility, preservation of
historical evidence/provenance, and current-code behavior. It does not apply any
original GTM method, start/resume execution, alter an authorization or rebuild a
project. The default historical subprocesses run only the original standard-library
maintenance checkers in a temporary exact Git snapshot.

Use `--current-only` to omit reproduction for a quick diagnostic. Its status is
`CURRENT_ONLY` with historical status `NOT_RUN`, never a historical PASS.

Phase 5's unchanged checker now passes directly on current code. Its frozen plans
predate the `discovery_version` label. The semantic snapshot projection ignores that
label while validating supported versions, preserving all rankings, reasons, design,
source identity and missing-input data. `check_run` still selects the exact replay
version; original serialized plan bytes remain bound by archived grant hashes.

Phase 7.5's unchanged checker still rejects current code because it asserts exact
old software hashes and no later registry entries. Do not change those expectations
or call its current-code failure a historical reproduction failure. The version-aware
review instead requires:

- Every original Phase 5/7.5 evidence file and Phase 7.5 project byte to match the
  pinned main commit, with exact path coverage.
- All original source/policy pins to remain exact except four explicitly declared
  software changes, each bound to exact before/after hashes.
- Every historical grant to remain unchanged, and only the exact separately reviewed
  archived HarborMint grant addition to exist. No general registry-extension exception.
- Current Workbench code to validate the saved SignalHarbor run's seven records,
  14 handoffs and seven final contributions, retain its PARTIAL experiment outcome,
  and deny new instruction application with its archived grant.
- The original unchanged checkers to pass with their exact historical code/policy,
  when reproduction is requested.

The new `hub/compatibility-profiles.json` is reviewed validation policy, not a grant.
Unexpected code drift, altered evidence/checkers, missing/added evidence paths,
changed earlier or additional grants, symlinks and current behavior regressions
fail closed. Future intended code or policy evolution requires explicit review of
this exact profile; it is not silently accepted.

Original checker files, baselines, frozen outcomes and source hashes are never
rewritten or made to return fictitious values. Older reports retain the failures
observed at their own milestones. Read the new review report separately from those
immutable historical results. This is bounded structural/behavioral compatibility,
not independent semantic QA or commercial validation.
