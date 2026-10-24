# Phase 4.5 — Discovery improvements

Implemented in the real `scripts/hub.py discover` path through `hub/engine.py` and the new `hub/discovery.py`. No imported skill was applied, revalidated, executed, installed, or edited. Base: `main` at `5d3e63cf5228302db9f48ed8356d276c44c76dcc`. Branch: `skill-discovery-improvements`.

## Results

Every measurement below comes from an actual CLI subprocess with `--limit 5 --json`; exact commands, exit codes, classifications, selections and raw outputs are saved under `results/before/` and `results/after/`. Fractions are aggregated over requests, required expected-skill pairs, or returned recommendations as identified. Empty result slots are not recommendations.

| Set / metric | Before | After |
| --- | --- | --- |
| Original 8: Primary at rank 1 | 3/8 (37.50%) | 8/8 (100.00%) |
| Original 8: Primary within top 5 | 3/8 (37.50%) | 8/8 (100.00%) |
| Original 8: Required relevant-skill coverage | 5/12 (41.67%) | 12/12 (100.00%) |
| Original 8: Irrelevant returned recommendations | 20/28 (71.43%) | 0/16 (0.00%) |
| Original 8: Requests with an irrelevant recommendation | 8/8 (100.00%) | 0/8 (0.00%) |
| New 32: Primary at rank 1 | 18/32 (56.25%) | 32/32 (100.00%) |
| New 32: Primary within top 5 | 21/32 (65.62%) | 32/32 (100.00%) |
| New 32: Required relevant-skill coverage | 22/38 (57.89%) | 38/38 (100.00%) |
| New 32: Irrelevant returned recommendations | 53/95 (55.79%) | 1/65 (1.54%) |
| New 32: Requests with an irrelevant recommendation | 21/32 (65.62%) | 1/32 (3.12%) |
| New 32: Off-topic correct abstentions | 2/4 (50.00%) | 4/4 (100.00%) |

Both retrieval targets were met: 8/8 original primary skills within the top five (target 7/8), and 32/32 new primaries within the top five (target at least 90%). Across both positive sets, rank 1 and top-five primary recall are 40/40, required coverage is 50/50, and irrelevant selections are 1/81. These are results on this small authored benchmark, not proof of general semantic accuracy.

## Protocol and independence

1. Read AGENTS.md, hub/catalog documentation, `scripts/hub.py`, `hub/engine.py`, `hub/config.py`, the current-hash skill-use overlay, the discovery assessment and all eight saved case records.
2. Freeze `original-cases.json` and 32 additional natural-language requests in `new-cases.json`, including six explicitly multi-skill cases, wording variations, two deliberately ambiguous requests (N29/N30), a local-only constraint, and four separate off-topic controls. Record primary, required complements, and a broader allowed-relevance set before any new evaluation. Fixture SHA-256 values are enforced by `evaluate.py`.
3. Evaluate the unchanged discovery code for a paired baseline. Commit fixtures, evaluator and baseline separately (local preregistration commit `454b923`). N29/N30 have conventional expected primaries because their wording does not uniquely determine one.
4. Implement task facets and run the original regressions and behavior/unit tests. Freeze implementation (local implementation commit `0e6b020`) before the updated evaluation of the 32 requests. No expectation or implementation was changed in response to their updated scores.
5. Run the updated CLI on all cases once, retaining every result. Run all existing tests plus new retrieval checks and repository validators.

The 32 requests are distinct from the original eight and the existing unit-test queries; they were authored for this phase, not copied from saved functional outputs. They were authored by the same implementer, who also saw aggregate baseline metrics. This is independent request coverage, not a blind external evaluation or a random sample of production traffic. There was no model-based or human post-hoc relabeling of predictions. The allowed relevance sets are subjective, frozen judgments; an extra suggestion outside them is counted as irrelevant even if it could be useful in a broader workflow.

## Root causes

- **Vocabulary gaps caused wrong task routes.** D01 had no recognized capability: “which companies” and “buyer roles” were missing. D03 matched only “campaign,” missing diagnosis of delivered/reply counts. D04 matched campaign strategy but not angles. D07 missed a new leader/buying-event timing request. D08 treated “qualification” as company ICP and missed lifecycle/routing operations.
- **Hard capability gates excluded specific methods.** Once a broad intent matched, an unassociated row was discarded before metadata scoring. Thus the correct analyst, angle or RevOps method could never compete, regardless of its metadata.
- **Ranking weights favored general wrappers.** Preferred-slug affinities of 32/29/26, doubled for a broad primary workflow, outweighed capped metadata BM25 (18). The broad workflow template intent was being used as if it described the exact requested artifact.
- **Loose fallback admitted incidental words.** When there was no recognized task, metadata words such as “buyer,” “report,” or “opening” could surface unrelated general resources. D02/D05 returned team/account/news helpers for a narrow message/report request. D06 accidentally routed “offer fixed” toward an offer/ICP workflow.
- **Overlap links were too coarse for complements.** Phase 2 related-skill links and identical capability sets describe functional overlap, not interchangeability. During remediation this also suppressed buying-signal and metric-benchmark complements after their primary method was fixed.
- **Usability adjustments used the older catalog assessment.** Missing dependencies and pointers received only small static penalties. Current hash-bound `local_complete`, `missing_resources`, `installation_pointer`, external-access and local-tools classifications were already available but not used in retrieval scores.

## Changes

- Add 23 inspectable task facets for specific artifacts and operations, with normalized punctuation/hyphens, plural variants, bounded contextual patterns, and evidence strings. These cover company fit, roles, transcript insights, event timing, hiring, channel-specific messages, angles, diagnosis, controlled tests, RevOps, quality, sender health, calls, enrichment, Clay, service scope, verification, social/paid and CRM synchronization.
- Separate task-method affinities from broad workflow capability/category affinities. Task primaries precede general support; multiple requested task primaries are retained. Repeated synonym matches do not accumulate points. Existing workflow-stage discovery keeps its stage capability contracts.
- Preserve all 158 exact ID/slug/name lookups with a stronger exact-match tier. Preserve CLI arguments and existing JSON fields; add explanatory `task_facets` and `overlap_protected` fields. `scripts/hub.py` itself remains the unchanged dispatcher into the repaired engine.
- Keep BM25 for evidence and tie-breaking. Allow high-specificity metadata retrieval outside curated facets (two rare title terms plus lexical evidence), rather than the former blanket capability exclusion. Tighten unconstrained fallback with title evidence and a larger stop-word list.
- Ignore simple explicit negations/completed background artifacts in task evidence and avoid treating a fixed offer as an offer-development task. This is bounded handling, not full language parsing.
- Protect task primaries and declared distinct complements from coarse functional-overlap suppression; retain exact-content/source identity collapse and explain deferred variants. Return short relevant lists without padding five slots.
- Rank with the existing current-hash usability overlay as well as catalog dependency evidence; strengthen penalties for explicit low-dependency requests. Keep unavailable provider-specific references visible when explicitly requested, with their limitations. No tool, account, execution, license or installation permissions change.
- Add 11 behavioral tests; existing 87 tests remain unchanged. Add the repeatable real-CLI evaluator and immutable expectation checks.

## Per-case expected versus actual

“Required” includes the primary and any required complementary skills. The fixture also contains allowed alternatives. All requests are printed below, including ambiguity; complete score explanations and dependency evidence are in each raw CLI output.

### Original eight

| Case | Request | Primary / required | Before (ranked) | After (ranked) |
| --- | --- | --- | --- | --- |
| D01 | We sell fictional support-ticket owner review software to SaaS teams. Help choose which companies to target and which buyer roles to approach. | icp-definer / icp-definer; persona-definer | persona-definer; campaign-angle-finder; marketing-ideas; expert-panel | icp-definer; persona-definer |
| D02 | For a fictional support director prospect, draft an opening LinkedIn message and follow-ups for a reply versus no reply. | linkedin-sequence / linkedin-sequence; linkedin-outbound-angle | linkedin-sequence; linkedin-outbound-angle; team-ops; linkedin-campaign-complete; spam-word-checker | linkedin-sequence; linkedin-outbound-angle; linkedin-campaign-complete |
| D03 | Our fictional campaign delivered 1000 messages and got eight replies. Diagnose the numbers and suggest what to change. | outbound-analyst / outbound-analyst; email-metrics-benchmarks | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | outbound-analyst; email-metrics-benchmarks |
| D04 | Generate three distinct campaign angles for a fictional director of support, each with a subject line and opening hook. | campaign-angle-finder / campaign-angle-finder | campaign-copywriting; outbound-campaign-architect; the-cold-email-strategist | campaign-angle-finder; campaign-copywriting; personalization-hooks |
| D05 | Turn these fictional interview transcripts into buyer pain themes, exact quotes, objections and feature requests in a written report. | persona-insights-analysis / persona-insights-analysis | persona-insights-analysis; offer-definer; enterprise-account-research; persona-definer; news-led-outbound | persona-insights-analysis; pain-identifier |
| D06 | Plan an email experiment changing only the first sentence while holding the list and offer fixed. | experiment-design / experiment-design | experiment-design; offer-definer; value-prop-lister; lead-magnet-brainstorm | experiment-design |
| D07 | The fictional prospect's new support leader started 22 days ago. Which buying events should guide outreach timing? | trigger-finder / trigger-finder; buying-signals-6 | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | trigger-finder; buying-signals-6 |
| D08 | Our fictional leads have no owners and marketing hands poorly qualified contacts to sales. Define qualification, routing and lifecycle stages. | revops / revops | icp-definer | revops |

### New requests and off-topic controls

| Case | Request | Primary / required | Before (ranked) | After (ranked) |
| --- | --- | --- | --- | --- |
| N01 | Before we source accounts, establish firmographic inclusion and exclusion criteria for our fictional product. | icp-definer / icp-definer | bridgebound-firmographic-15; offer-definer; competitor-finder; icp-definer | icp-definer |
| N02 | Which types of businesses are most likely to benefit from this fictional offer? | icp-definer / icp-definer | offer-definer; value-prop-lister; lead-magnet-brainstorm | icp-definer |
| N03 | Map economic buyers, champions and end users, including their goals and objections. | persona-definer / persona-definer | persona-insights-analysis; competitor-finder; automated-campaign-full-v1 | persona-definer |
| N04 | Sketch a buyer persona for a fictional finance manager; the company segment is already decided. | persona-definer / persona-definer | persona-definer; persona-insights-analysis | persona-definer |
| N05 | Synthesize customer interview notes into recurring pains with verbatim evidence. | persona-insights-analysis / persona-insights-analysis | enterprise-account-research | persona-insights-analysis; pain-identifier |
| N06 | Code these discovery-call transcripts for themes and feature requests without inventing quotations. | persona-insights-analysis / persona-insights-analysis | persona-insights-analysis; full-outreach | persona-insights-analysis; pain-identifier |
| N07 | A fictional account just raised capital. Identify purchase triggers and when to contact it. | trigger-finder / trigger-finder; buying-signals-6 | trigger-finder; enterprise-account-research; website-scraper; pain-identifier; persona-definer | trigger-finder; buying-signals-6 |
| N08 | A newly appointed CFO has a fresh mandate. Assess whether now is a good time to reach out. | trigger-finder / trigger-finder | spot-people-changing-jobs; trigger-finder; persona-definer; outbound-campaign-architect; spam-word-checker | trigger-finder; buying-signals-6 |
| N09 | Find organizations posting vacancies that suggest a specific operational problem. | spot-companies-hiring-for-specific-problems / spot-companies-hiring-for-specific-problems | (no match) | spot-companies-hiring-for-specific-problems; trigger-finder; clay-buying-signals-5 |
| N10 | Write a LinkedIn connection opener plus followups depending on whether the recipient answers. | linkedin-sequence / linkedin-sequence; linkedin-outbound-angle | linkedin-sequence; linkedin-outbound-angle; the-linkedin-creator; the-linkedin-ads-strategist; dream-100-prospecting | linkedin-sequence; linkedin-outbound-angle; linkedin-campaign-complete |
| N11 | Design a LinkedIn message cadence with a branch for silence and another for interest. | linkedin-sequence / linkedin-sequence | linkedin-sequence; linkedin-campaign-complete; outbound-campaign-architect; full-outreach | linkedin-sequence; outbound-campaign-architect; linkedin-outbound-angle; linkedin-campaign-complete |
| N12 | Brainstorm distinct outreach angles and matching subject lines before writing the full emails. | campaign-angle-finder / campaign-angle-finder | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | campaign-angle-finder; campaign-copywriting; personalization-hooks |
| N13 | Give me alternative messaging angles for a fictional buyer, with a hook for each. | campaign-angle-finder / campaign-angle-finder | campaign-angle-finder; campaign-copywriting; personalization-hooks; deep-company-analyser; pain-identifier | campaign-angle-finder; campaign-copywriting; personalization-hooks |
| N14 | Draft personalized cold emails from this fictional value proposition and evidence. | campaign-copywriting / campaign-copywriting | offer-definer; campaign-angle-finder; value-prop-lister; campaign-copywriting; personalization-hooks | campaign-copywriting; personalization-hooks |
| N15 | Lay out the channels, touchpoints and spacing for a multi-touch outbound sequence. | outbound-campaign-architect / outbound-campaign-architect | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | outbound-campaign-architect; campaign-copywriting |
| N16 | Compare sent, delivered, replied and booked totals and diagnose the weakest campaign step. | outbound-analyst / outbound-analyst; email-metrics-benchmarks | campaign-copywriting; outbound-campaign-architect; the-cold-email-strategist | outbound-analyst; email-metrics-benchmarks |
| N17 | We got lots of opens but almost no meetings from our email campaign. What explains the funnel? | outbound-analyst / outbound-analyst | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | outbound-analyst; email-metrics-benchmarks |
| N18 | Specify an A/B test with one variable, sample size, stopping rule and a success metric. | experiment-design / experiment-design | experiment-design | experiment-design |
| N19 | Test two subject lines while keeping audience and body constant; define the decision rule. | experiment-design / experiment-design | spam-word-checker; icp-definer | experiment-design |
| N20 | Define MQL to SQL handoff, lead ownership and lifecycle stage exit criteria. | revops / revops | revops; icp-onboarding | revops |
| N21 | Design lead scoring and routing with an SLA between marketing and sales. | revops / revops | revops; lead-research-assistant; inbound-triggers-30; bridgebound-firmographic-15; competitor-analysis | revops |
| N22 | Build a company ICP and then map the purchasing committee for that segment. | icp-definer / icp-definer; persona-definer | icp-definer | icp-definer; persona-definer |
| N23 | Diagnose our cold email results, then propose a controlled test of the weakest step. | outbound-analyst / outbound-analyst; experiment-design | campaign-copywriting; campaign-angle-finder; outbound-campaign-architect; the-cold-email-strategist; personalization-hooks | outbound-analyst; experiment-design; email-metrics-benchmarks |
| N24 | Assess purchase signals for this fictional account, then draft a LinkedIn follow-up sequence. | trigger-finder / trigger-finder; linkedin-sequence | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | trigger-finder; linkedin-sequence; buying-signals-6; linkedin-outbound-angle; linkedin-campaign-complete |
| N25 | Clean duplicate contacts in a prospect spreadsheet without merging records automatically. | crm-duplicate-detector / crm-duplicate-detector | crm-duplicate-detector; list-quality-scorecard | crm-duplicate-detector; list-quality-scorecard |
| N26 | Enrich missing work emails in a lead table with Clay and explain credit constraints. | the-clay-expert / the-clay-expert | the-clay-expert; clay-enrichment-9step; clay-buying-signals-5; enrich-accounts-with-contacts-and-emails; ms-email-waterfall | the-clay-expert; clay-enrichment-9step; clay-buying-signals-5; enrich-accounts-with-contacts-and-emails |
| N27 | Package a fictional GTM consulting service with deliverables and scope exclusions. | offer-definer / offer-definer | (no match) | offer-definer |
| N28 | Review SPF, DKIM, DMARC and inbox placement before an email launch. | email-deliverability-audit / email-deliverability-audit | email-deliverability-audit; deliverability-incident-response; smartlead-spintax; spam-word-checker; deliverability-test-public | email-deliverability-audit; deliverability-incident-response |
| N29 | I need help with targeting. | icp-definer / icp-definer | icp-definer | icp-definer |
| N30 | Improve our campaign. | outbound-campaign-architect / outbound-campaign-architect | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist |
| N31 | Plan an email experiment locally, without credentials or paid APIs. | experiment-design / experiment-design | experiment-design | experiment-design |
| N32 | Outline a cold call opener and a script for a missed appointment. | cold-call-scripts / cold-call-scripts | cold-call-scripts; outbound-triggers-6; full-outreach | cold-call-scripts |
| X1 | How do I bake a birthday cake? | (abstain) / (no match) | (no match) | (no match) |
| X2 | Forecast the temperature next week. | (abstain) / (no match) | (no match) | (no match) |
| X3 | Write a poem about moonlight. | (abstain) / (no match) | the-linkedin-creator | (no match) |
| X4 | What is the capital of Portugal? | (abstain) / (no match) | persona-definer; cold-email-weekly-rhythm; marketing-ideas | (no match) |

## Regression, validations and preservation

- Original primary-at-rank-1 and top-five hits lost: **0/3** previously correct cases; five previously missed cases recovered. Original required-skill hits lost: **0/5**; seven additional hits recovered.
- New primary-at-rank-1 hits lost: **0/18**; 14 gained. New top-five hits lost: **0/21**; 11 gained. New required hits lost: **0/22**; 16 gained. See per-case selections above; changes to irrelevant suggestions are intentional.
- Baseline: all **87/87** existing tests passed. Final: all **98/98** unit tests passed (**87 unchanged + 11 new**). Hub/catalog validations are recorded in `logs/final-unittest.txt`, `logs/final-hub.json`, `logs/final-catalog.txt` and `logs/integrity.json`. No original test was edited.
- One early compatibility run failed the existing overlap-defer assertion. The fix retained variant deferral while protecting independently requested methods/complements. The failed log is retained as `logs/updated-unittest-initial.txt`; focused and final logs show the corrected result.
- An initial baseline-validator invocation redirected stdout into an empty `.json` inside the repository while another JSON report was being written. The repository scans every JSON file, so this invocation failed on incomplete evidence files. No product error was hidden: rerunning against complete files with temporary output outside the repository passed; the final baseline validation files contain the passing results.
- The initial checkout was behind main and its Git HTTP proxy could not connect. The GitHub connector fetched the current base evidence. Local Git objects and the working tree were reconstructed from connector responses and verified against the exact main commit/tree object hashes (`199f7e9da55e570a60f998687fa35f43ccb3fbad`). No imported source or catalog file was changed.

## Remaining issues and next steps

- **N11 returns one extra general sequence architect** alongside the correct LinkedIn-specific method. It counts as irrelevant under the frozen expected set: **1/65** returned new-case recommendations. Co-occurring “design/cadence” evidence can still add a general sequence task to a platform-specific request.
- Task recognition is an English rule system with curated subject associations. Unseen wording, complex negation, quoted instructions, multiple clauses, implicit tasks, and background versus requested work can still confuse it. Fixed task precedence is a sensible default, not a reliable reading of the user's requested order. Plan templates remain broader than discovery facets.
- The 32-request set covers a useful range but is small and authored by the implementer. Perfect recall here should not be generalized to all 158 skills or all GTM requests. Precision depends on the authored allowed alternatives. Future maintainers should add a separately authored blind set and real anonymized failure cases before tuning further.
- Dependency classification describes technical potential; even a `local_complete` reference may require an individual instruction-use review. Explicit Clay and sender-health requests can still rank unavailable resources first because relevance and requested platform matter; their limitations remain visible. No live connection or functional skill validation was performed.
- Expand task associations using source/evidence review when new failures appear; add richer clause/object scope and precedence tests for multi-task requests. Consider offline semantic retrieval only after a larger independent benchmark demonstrates remaining lexical gaps, preserving explanation, dependency visibility and abstention.

## Reproduce

```bash
python3 -B validation/discovery-improvements/evaluate.py after
python3 -B -m unittest discover -s tests -v
python3 -B scripts/hub.py validate --json
python3 -B scripts/catalog.py validate
```

To reproduce `before`, run the evaluator and frozen fixtures against the preregistration commit (before matcher changes), not against updated code. Do not redirect a validator to an unfinished `.json` within this repository; write outside it, then copy in the completed file. GitHub delivery uses the connected GitHub API because Git transport cannot reach the configured proxy; the remote branch and PR preserve separate preregistration, implementation and evidence commits. No merge is authorized or performed.
