# Skill-discovery assessment — actual repository CLI

Eight natural-language fictional requests were recorded with expected skills before invocation. Each actual command used scripts/hub.py discover REQUEST --limit 5 --json. Exact argument arrays, exit codes, selections and raw stdout/stderr are saved per case. No request explicitly named a skill. The baseline review overlay was restored before testing; discovery code and configuration are unchanged.

| Case | Requested task | Expected primary | Actual selections, ranked | Finding |
| --- | --- | --- | --- | --- |
| D01 | Company targets and buyer roles | icp-definer | persona-definer; campaign-angle-finder; marketing-ideas; expert-panel | Buyer-role match found; company ICP method missing |
| D02 | LinkedIn opener and reply/no-reply follow-ups | linkedin-sequence | linkedin-sequence; linkedin-outbound-angle; team-ops; linkedin-campaign-complete; spam-word-checker | Primary rank1; both expected present; team-ops is a poor fit and lacks resources |
| D03 | Diagnose campaign numbers | outbound-analyst | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | Both expected analytic methods missing; design/copy route substituted |
| D04 | Three angles, subjects and hooks | campaign-angle-finder | campaign-copywriting; outbound-campaign-architect; the-cold-email-strategist | Specific angle method missing |
| D05 | Transcript themes, quotes, objections and requests | persona-insights-analysis | persona-insights-analysis; offer-definer; enterprise-account-research; persona-definer; news-led-outbound | Primary rank1; account/news suggestions unnecessary for pasted transcripts |
| D06 | Single-variable email experiment | experiment-design | experiment-design; offer-definer; value-prop-lister; lead-magnet-brainstorm | Primary rank1; other selections broader than requested |
| D07 | New leader and buying-event timing | trigger-finder | outbound-campaign-architect; campaign-copywriting; the-cold-email-strategist | Both expected signal/timing methods missing |
| D08 | Qualification, routing and lifecycle | revops | icp-definer | RevOps missing; ICP alone cannot satisfy handoff-system design |

Primary-at-rank1: **3/8**. Primary anywhere in top5: **3/8**. Expected-set hits: **5/12 (41.7%)** across the eight predeclared sets. D01 has partial relevance despite missing its primary. These small hand-authored cases illustrate failures; they are not a comprehensive retrieval benchmark. Other returned skills are not all irrelevant.

Code inspection suggests a mechanism: hardcoded capability/category affinities combine with capped metadata BM25 and overlap diversification. A broad interpreted capability can filter or outweigh a specific method. Discovery searches metadata and catalog associations; it does not apply SKILL.md or test the GTM deliverable.

Future remediation, not implemented: add regressions for company targeting, metric diagnosis, angles, timing and RevOps; inspect intent rules/preferred mappings and relevance filtering; retain dependency visibility while avoiding missing-resource wrappers ahead of specific self-contained methods. Re-evaluate on a larger unseen request set.

Fresh-session native Codex auto-discovery was not tested. These are genuine executions of the repository discovery CLI, separate from the 42 model-applied functional tests.
