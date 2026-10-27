# Frozen discovery evaluation

The 48 new expectations were frozen and hashed before source edits; the actual pre-change engine was measured before implementation. Freeze SHA-256: `780715406307588628f2e51c69a16a4471382fab498495a820e5005bdd1f5d9b`. Expectations were not rewritten. Groups include copy QA, creative writing, compound tasks, sender infrastructure, related methods, six negatives and four bounded ambiguities. There are 38 primary-positive cases and 17 required companion instances.

| Metric, new 48 | Before | After |
|---|---:|---:|
| top one accuracy | 22/38 (57.89%) | 38/38 (100.0%) |
| primary top five | 24/38 (63.16%) | 38/38 (100.0%) |
| top five recall | 27/55 (49.09%) | 55/55 (100.0%) |
| required companion recall | 3/17 (17.65%) | 17/17 (100.0%) |
| irrelevant recommendations | 56/102 (54.9%) | 0/78 (0.0%) |
| clarification accuracy | 44/48 (91.67%) | 48/48 (100.0%) |
| negative abstention | 6/6 (100.0%) | 6/6 (100.0%) |

Top-five recall counts all expected primary and companion targets (55 total); primary coverage is separately reported. Irrelevance counts returned slugs outside the frozen relevance whitelist, not every unused slot in five. Clarification accuracy includes positive, negative and ambiguous cases. The four new ambiguity patterns intentionally produce questions, not recommendations.

| Prior frozen set | Cases | Top-one before → after | Clarification before → after | Out-of-whitelist count before → after |
|---|---:|---|---|---|
| validation/discovery-improvements/original-cases.json | 8 | 8/8 → 8/8 | 8/8 → 8/8 | 0/16 → 0/16 |
| validation/discovery-improvements/new-cases.json | 36 | 32/32 → 32/32 | 36/36 → 36/36 | 1/65 → 4/68 |
| validation/phase-6-scale/discovery/cases.json | 120 | 100/100 → 100/100 | 115/120 → 115/120 | 4/169 → 9/174 |
| validation/phase-6-scale/discovery/holdout.json | 12 | 11/11 → 11/11 | 12/12 → 12/12 | 8/19 → 9/20 |
| validation/phase-6-1/fixtures/paraphrases.json | 40 | 40/40 → 40/40 | 40/40 → 40/40 | 3/67 → 3/67 |
| validation/phase-6-1/fixtures/conflicts.json | 24 | 0/0 → 0/0 | 24/24 → 24/24 | 23/23 → 24/24 |
| validation/phase-6-1/fixtures/original-conflicts.json | 5 | 0/0 → 0/0 | 5/5 → 5/5 | 0/0 → 0/0 |

No primary top-one/top-five, required companion or clarification outcome regressed on the previous frozen sets. This does **not** mean every metric was perfect. Phase 6 retains five clarification misses (115/120). The strict old relevance whitelists produce additional outside-whitelist recommendations in some cases; exact case-level additions are preserved in `results/discovery-comparison.json`, rather than relabeled to erase the change. Additions include the newly required copy-screening companion and improved matching on under-specified related tasks. In Phase 6.1 conflict fixtures without primary/relevance labels, all returned slugs count outside the empty whitelist; those cases judge clarification behavior, not ranking relevance. Those counters are disclosed, not claimed as an improvement.

This is a bounded rule-based engine evaluated on known fixtures, not universal semantic accuracy, a randomized holdout study or permission to apply retrieved skills. Version-1 replay is retained for historical plans; new projects bind version 2. Raw actual results, fixture hashes and per-case scoring appear in `results/discovery-{before,after}.json` and compressed raw payloads. Run `python3 -B validation/phase-7-6-usability/evaluate_discovery.py after` to reproduce the current side; do not overwrite the saved before run with new code.
