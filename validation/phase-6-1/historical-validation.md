# Version-aware historical validation

The reviewed registry `hub/historical-evidence.json`has schema version1and a named `functional-v1`profile. It pins an evidence directory,170file hashes,the original checker path/hash,an exact evidence commit(`73d49eb…`)and the original protected-source snapshot commit(`9091614…`). The metadata's own starting commit must agree. Profiles are repository policy reviewed like code;briefs,outputs and caller approval flags cannot create them. No profile grants instruction,tool or external-action permission.

The validator:

1. Validates profile shape,relative containment and symlink boundaries;requires full40-character commit IDs and locally available commit objects.
2. Requires exact inventory coverage and hashes for all170saved evidence files,then confirms those bytes against the pinned Git evidence commit.
3. Reads all183original protected-source/policy files from the pinned snapshot and verifies the original metadata hashes. The unchanged standing-review overlay must also match.
4. Reports current-file differences separately. Drift in imports,catalog or native skill files is an integrity FAIL even if an old snapshot can reproduce. Expected later code/policy evolution is a compatibility limitation,not silently treated as source corruption or current permission.
5. Copies only verified bytes into an isolated temporary snapshot and runs the exact hash-bound original repository checker. Its result writes into that temporary copy,never the historical evidence tree.
6. Returns named statuses and diagnostics. Historical PASS/current PARTIAL yields overallPARTIAL. Missing pinned Git objects produce BLOCKED;unsafe paths,tampering,source drift or checker failure produce FAIL. PASS overall is reserved for both axes passing.

Current result:historical reproducibility PASS for42records;the old38PASS/4PARTIAL application judgments remain unchanged. Current compatibility PARTIAL lists AGENTS.md,hub/engine.py,hub/skill_use.py,and scripts/hub.py. Current software is evaluated separately by168unit tests plusHub/catalog andPhase5/6/6.1evidence validators. The new controller does not assert that the unmodified old checker directly passes on current policy/code.

No historical grant is activated,global review weakened or evidence hash rewritten. A future historical suite should receive its own reviewed profile/version rather than mutate `functional-v1`. The controller executes only the pinned original standard-library repository checker,not imported skill code. Audit copies may use the original read-only Git object store;the CLI exposes no caller-provided profile file or alternate checker path.

Limits:the registry and Git object store are repository trust anchors,not signed author identities. A privileged editor could change trusted policy;hashes detect drift relative to those anchors,not dishonesty by their author. Historical structural reproducibility does not establish semantic correctness,commercial effectiveness or current-code compatibility. An incomplete shallow clone may need the pinned objects supplied before this offline audit can proceed;the validator never fetches them automatically.
