# Reproduced defects and remaining weaknesses

## Fixed local software defects

| ID | Before and root cause | Change and after | Classification |
| --- | --- | --- | --- |
| F6-01 | Valid JSON scalars/arrays in catalog,review overlay or run evidence reached `.get()` without object validation; CLI workflow-check printed an AttributeError traceback and exit1 | Check object schema before field access; add `read_object` for run evidence. Scalar/array fixtures now receive ValueError/CLI exit2,without traceback | Software bug and missing schema coverage |
| F6-02 | Explicit `steps:null`,false,0,empty string or object used a falsy check and became `awaiting_codex_design` | Validate present steps as a list before discovery; explicit invalid types reject. An absent/empty list still means no supplied design | Software bug and missing input coverage |
| F6-03 | Graph nodes and IDs were indexed/hashed before validation; missing IDs,scalar nodes and list/dict IDs raised KeyError/TypeError | Validate node objects and nonempty string IDs first; meaningful ValueError rejection before set operations | Software bug and missing graph coverage |

Original output: [before-remediation.txt](before-remediation.txt). Rerun: [after-remediation.txt](after-remediation.txt). Full regression: [post-fix-unittest.txt](../reports/post-fix-unittest.txt).12 new test methods,all passing after remediation; full suite152/152. No imported file or discovery ranking rule changed.

## Unresolved, ordered by impact

| Priority | Finding and evidence | Impact / next work |
| --- | --- | --- |
| P1 | All five conflicting requests D116–D120 still receive recommendations | Discovery is subject retrieval,not a reliable contradiction/safety-intent classifier. Never treat a recommendation as permission. Add a separately designed clarification outcome and fresh evaluation set in a later phase |
| P2 | D015 “Segment accounts for a fictional niche engineering staffing business” returns no match,while4/5 staffing phrasings work | Bounded lexical facets miss a natural segmentation paraphrase. Record this as a matcher design limitation; no fixture-tuned synonym patch here |
| P2 | Old functional checker fails on current AGENTS.md/code hashes even at baseline | Its immutable historical pinning is not a rolling current-code suite. Untouched checker passes all42 records against its exact historical snapshot. Keep baseline failure visible; do not say it passes against current code |
| P2 | All eight applications share four methods; assessments use the producing model | Method breadth,scoring calibration and unseen-domain quality are unproved. Independent reviewers and broader original-method selection are future work |
| P2 | Registry is editable trusted repository policy,not signed identity | Hashes detect drift,not malicious authorized policy editing or false authored declarations. No architecture redesign attempted |
| P2 | External-service candidates remain unavailable; vendor claims and contact specificity unverified | Verification,deliverability diagnosis against real mailboxes,live research,integrations and market effectiveness remain outside readiness |
| P3 | Missing inputs can outrank review-required in top-level status | Full per-step authorization remains visible; callers should inspect all blockers,not only top-level status |
| P3 | Warm sequential sample,small cold sample,no concurrent workers or real operations | Latencies describe this environment only; no production throughput or resource-capacity claim |

The main benchmark has12/176 recommendations outside frozen relevance sets; eight occur on contradiction requests. Four others may be defensible broad alternatives,so the strict6.82% rate should not be treated as independent human precision. Raw responses are retained.

## Harness and environment failures

The initial baseline harness redirected validator output into empty JSON files within the scanned repository; validation correctly rejected them. The empty outputs were removed and capture-before-save used for successful reruns. This was an operator/harness error,not a Hub defect. The old functional checker failure was separately reproduced before changes and preserved in `reports/baseline-functional.json`.

Shell Git fetch failed to connect to the configured proxy. GitHub delivery uses the existing connected app; no proxy bypass,new package,credential discovery,external GTM service or customer data was used. The current task explicitly authorizes repository delivery.
