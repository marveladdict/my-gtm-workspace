# Instruction-use inventory of the preserved collection

All 158 complete local instruction files were read as untrusted material for this assessment. No skill code, installs, accounts, or services were used. Assessments record authored notes and source line numbers, not copies of third-party instructions. The original files and existing catalog remain unchanged.

This inventory distinguishes complete **local text deliverables within the stated scope** from completion of an operational deployment. Inputs may be fictional supplied documents/metrics; the classification never permits inventing missing observations. Installation pointers contain no substantive local method. Missing required companions/subskills take priority as the primary category even if APIs are also needed. Resource lists in the JSON retain additional blockers.

| Primary technical category | Count | Meaning |
| --- | ---: | --- |
| Local text deliverable | 42 | Self-contained conversational method for the described scope; optional later tooling/actions remain separate |
| Missing resources | 50 | Required companion instructions, scripts, schemas, or routed subskills absent |
| External installation pointers | 48 | Local stub points to a package instead of supplying the method |
| External access required | 14 | Full primary workflow requires web discovery, an API, accounts, or purchases |
| Local tools required | 4 | Full primary workflow requires rendering/code or Claude-specific orchestration |
| Total | 158 | Mutually exclusive primary categories |

Thus **42 are potentially usable for scoped local text work; 116 have actual dependencies for their full primary workflow**. The latter may still contain useful partial planning guidance. External access required does not always mean a paid API: public browsing is external access too. A service mention alone is not a required integration.

Only **original icp-definer** has completed the focused safety/compatibility/rights-boundary decision and actual application test in this change. Other local candidates have technical assessments, not automatic instruction-use approval. Codex can review each under the owner's standing request without another approval merely to read Markdown. Tools, external actions, installation, and redistribution always remain separate scopes.

Important scope caveats: marketing-ideas supports its inline 3–5 idea recommendation, not the missing full idea library/deep dive. Cold-call-scripts supports inline call/no-show/voicemail drafts, not the absent objection reference. RevOps supports a recommendation document, not its missing implementation playbooks. Deliverability incident response supports triage recommendations from supplied fictional evidence, not live diagnosis/remediation. These limits are part of eligibility; do not claim completion of unavailable branches.

Provenance/license findings remain as recorded in the unchanged catalog; this inventory establishes no rights grant. [The policy](skill-review-and-activation.md) explains narrow private instruction use, individual review, and explicit restrictions. [Original icp-definer review](phase-4-icp-skill-review.md) and [actual application](../experiments/imported-icp-application/result.md) show the first permitted test.

For notes, required resources, optional external steps, evidence lines, exact hashes, and decisions, read [the machine-readable overlay](../hub/skill-use-reviews.json), or run:

```bash
python3 -B scripts/hub.py skill-use
python3 -B scripts/hub.py skill-use icp-definer --json
```

The command is a read-only report, not an execution engine. Category counts are full-text technical judgments, not runtime certifications or automated safety guarantees.

## All reviewed files

| Skill | Primary classification | Local reasoning scope | Instruction decision |
| --- | --- | --- | --- |
| [agent-team](../skills-library/agent-orchestration/agent-team/SKILL.md) | missing_resources | partial | review_required |
| [closed-loop-analytics-upgrade](../skills-library/analytics/closed-loop-analytics-upgrade/SKILL.md) | local_complete | complete | review_required |
| [positive-reply-scoring](../skills-library/analytics/positive-reply-scoring/SKILL.md) | missing_resources | partial | review_required |
| [AI Revenue Intelligence](../skills-library/analytics/revenue-intelligence/SKILL.md) | missing_resources | partial | review_required |
| [auto-research-public](../skills-library/campaign-launch/auto-research-public/SKILL.md) | missing_resources | partial | review_required |
| [automated-campaign-full-v1](../skills-library/campaign-launch/automated-campaign-full-v1/SKILL.md) | missing_resources | partial | review_required |
| [clay-buying-signals-5](../skills-library/clay-workflows/clay-buying-signals-5/SKILL.md) | installation_pointer | none | review_required |
| [clay-enrichment-9step](../skills-library/clay-workflows/clay-enrichment-9step/SKILL.md) | installation_pointer | none | review_required |
| [The Clay Expert](../skills-library/clay-workflows/the-clay-expert/SKILL.md) | installation_pointer | none | review_required |
| [Content Eval](../skills-library/content-ops/content-eval/SKILL.md) | missing_resources | partial | review_required |
| [expert-panel](../skills-library/content-ops/expert-panel/SKILL.md) | missing_resources | partial | review_required |
| [marketing-team](../skills-library/content-ops/marketing-team/SKILL.md) | missing_resources | partial | review_required |
| [social-content](../skills-library/content-ops/social-content/SKILL.md) | installation_pointer | none | review_required |
| [autoresearch](../skills-library/conversion-optimization/autoresearch/SKILL.md) | external_access_required | partial | review_required |
| [AI Conversion Ops](../skills-library/conversion-optimization/conversion-ops/SKILL.md) | missing_resources | partial | review_required |
| [form-cro](../skills-library/conversion-optimization/form-cro/SKILL.md) | installation_pointer | none | review_required |
| [page-cro](../skills-library/conversion-optimization/page-cro/SKILL.md) | installation_pointer | none | review_required |
| [popup-cro](../skills-library/conversion-optimization/popup-cro/SKILL.md) | installation_pointer | none | review_required |
| [signup-flow-cro](../skills-library/conversion-optimization/signup-flow-cro/SKILL.md) | installation_pointer | none | review_required |
| [campaign-copywriting](../skills-library/copywriting/campaign-copywriting/SKILL.md) | local_complete | complete | review_required |
| [deepline-agent-light](../skills-library/data-enrichment/deepline-agent-light/SKILL.md) | missing_resources | partial | review_required |
| [ms-ai-agent-light](../skills-library/data-enrichment/ms-ai-agent-light/SKILL.md) | missing_resources | partial | review_required |
| [ms-ai-google-search-agent](../skills-library/data-enrichment/ms-ai-google-search-agent/SKILL.md) | missing_resources | partial | review_required |
| [deliverability-incident-response](../skills-library/deliverability/deliverability-incident-response/SKILL.md) | local_complete | complete | review_required |
| [deliverability-test-public](../skills-library/deliverability/deliverability-test-public/SKILL.md) | missing_resources | partial | review_required |
| [email-deliverability-audit](../skills-library/deliverability/email-deliverability-audit/SKILL.md) | missing_resources | partial | review_required |
| [ms-cold-email-domain-health-check](../skills-library/deliverability/ms-cold-email-domain-health-check/SKILL.md) | external_access_required | partial | review_required |
| [ms-verify-email](../skills-library/deliverability/ms-verify-email/SKILL.md) | missing_resources | partial | review_required |
| [smartlead-spintax](../skills-library/deliverability/smartlead-spintax/SKILL.md) | local_complete | complete | review_required |
| [spam-word-checker](../skills-library/deliverability/spam-word-checker/SKILL.md) | local_complete | complete | review_required |
| [Agent Browser](../skills-library/development/agent-browser/SKILL.md) | installation_pointer | none | review_required |
| [Better Auth Best Practices](../skills-library/development/better-auth-best-practices/SKILL.md) | installation_pointer | none | review_required |
| [Claude Skills CLI](../skills-library/development/claude-skills-cli/SKILL.md) | installation_pointer | none | review_required |
| [Clone Site](../skills-library/development/clone-site/SKILL.md) | missing_resources | partial | review_required |
| [Context Engineering](../skills-library/development/context-engineering/SKILL.md) | installation_pointer | none | review_required |
| [OpenSkills Loader](../skills-library/development/openskills-loader/SKILL.md) | installation_pointer | none | review_required |
| [React Best Practices](../skills-library/development/react-best-practices/SKILL.md) | installation_pointer | none | review_required |
| [Skill Creator](../skills-library/development/skill-creator/SKILL.md) | installation_pointer | none | review_required |
| [Supabase Postgres Best Practices](../skills-library/development/supabase-postgres-best-practices/SKILL.md) | installation_pointer | none | review_required |
| [Web Artifacts Builder](../skills-library/development/web-artifacts-builder/SKILL.md) | installation_pointer | none | review_required |
| [MCP Builder](../skills-library/devops/mcp-builder/SKILL.md) | installation_pointer | none | review_required |
| [SkillPort](../skills-library/devops/skillport/SKILL.md) | installation_pointer | none | review_required |
| [ms-email-waterfall](../skills-library/email-enrichment/ms-email-waterfall/SKILL.md) | missing_resources | partial | review_required |
| [ms-hypertide-swap-domains](../skills-library/email-infrastructure/ms-hypertide-swap-domains/SKILL.md) | external_access_required | partial | review_required |
| [ms-porkbun-domains-checkout](../skills-library/email-infrastructure/ms-porkbun-domains-checkout/SKILL.md) | external_access_required | partial | review_required |
| [Churn Prevention](../skills-library/growth-engineering/churn-prevention/SKILL.md) | installation_pointer | none | review_required |
| [crm-duplicate-detector](../skills-library/growth-engineering/crm-duplicate-detector/SKILL.md) | local_tools_required | partial | review_required |
| [free-tool-strategy](../skills-library/growth-engineering/free-tool-strategy/SKILL.md) | installation_pointer | none | review_required |
| [Growth Engine](../skills-library/growth-engineering/growth-engine/SKILL.md) | missing_resources | partial | review_required |
| [Lead Magnets](../skills-library/growth-engineering/lead-magnets/SKILL.md) | installation_pointer | none | review_required |
| [pipeline-analysis](../skills-library/growth-engineering/pipeline-analysis/SKILL.md) | local_tools_required | partial | review_required |
| [referral-program](../skills-library/growth-engineering/referral-program/SKILL.md) | installation_pointer | none | review_required |
| [buying-signals-6](../skills-library/gtm-strategy/buying-signals-6/SKILL.md) | local_complete | complete | review_required |
| [Claude Persona](../skills-library/gtm-strategy/claude-persona/SKILL.md) | installation_pointer | none | review_required |
| [competitor-finder](../skills-library/gtm-strategy/competitor-finder/SKILL.md) | external_access_required | partial | review_required |
| [gtm-action-thinker](../skills-library/gtm-strategy/gtm-action-thinker/SKILL.md) | local_complete | complete | review_required |
| [gtm-philosophy](../skills-library/gtm-strategy/gtm-philosophy/SKILL.md) | local_complete | complete | review_required |
| [gtm-plays-11](../skills-library/gtm-strategy/gtm-plays-11/SKILL.md) | local_complete | complete | review_required |
| [icp-definer](../skills-library/gtm-strategy/icp-definer/SKILL.md) | local_complete | complete | approved |
| [market-research-edp](../skills-library/gtm-strategy/market-research-edp/SKILL.md) | external_access_required | partial | review_required |
| [offer-definer](../skills-library/gtm-strategy/offer-definer/SKILL.md) | local_complete | complete | review_required |
| [outreach-4-categories](../skills-library/gtm-strategy/outreach-4-categories/SKILL.md) | local_complete | complete | review_required |
| [persona-definer](../skills-library/gtm-strategy/persona-definer/SKILL.md) | local_complete | complete | review_required |
| [value-prop-lister](../skills-library/gtm-strategy/value-prop-lister/SKILL.md) | local_complete | complete | review_required |
| [Cold Email Domain Setup: Dynadot + Zapmail (Public Edition)](../skills-library/infrastructure/zapmail-domain-setup-public/SKILL.md) | external_access_required | partial | review_required |
| [linkedin-campaign-complete](../skills-library/linkedin/linkedin-campaign-complete/SKILL.md) | local_complete | complete | review_required |
| [linkedin-limits-warmup](../skills-library/linkedin/linkedin-limits-warmup/SKILL.md) | local_complete | complete | review_required |
| [linkedin-outbound-angle](../skills-library/linkedin/linkedin-outbound-angle/SKILL.md) | local_complete | complete | review_required |
| [linkedin-sequence](../skills-library/linkedin/linkedin-sequence/SKILL.md) | local_complete | complete | review_required |
| [linkedin-content](../skills-library/linkedin/the-linkedin-creator/SKILL.md) | missing_resources | partial | review_required |
| [CompanyEnrich](../skills-library/list-building/companyenrich/SKILL.md) | installation_pointer | none | review_required |
| [enrich-accounts-with-contacts-and-emails](../skills-library/list-building/enrich-accounts-with-contacts-and-emails/SKILL.md) | missing_resources | partial | review_required |
| [FULL CSV](../skills-library/list-building/full-csv/SKILL.md) | installation_pointer | none | review_required |
| [FULL LOOKALIKE](../skills-library/list-building/full-lookalike/SKILL.md) | installation_pointer | none | review_required |
| [FULL TALENT](../skills-library/list-building/full-talent/SKILL.md) | installation_pointer | none | review_required |
| [lead-research-assistant](../skills-library/list-building/lead-research-assistant/SKILL.md) | external_access_required | partial | review_required |
| [lead-sources-guide](../skills-library/list-building/lead-sources-guide/SKILL.md) | local_complete | complete | review_required |
| [niche-data-finder](../skills-library/list-building/niche-data-finder/SKILL.md) | external_access_required | partial | review_required |
| [list-building](../skills-library/list-building/the-list-architect/SKILL.md) | missing_resources | partial | review_required |
| [website-scraper](../skills-library/list-building/website-scraper/SKILL.md) | external_access_required | partial | review_required |
| [list-quality-scorecard](../skills-library/list-qa/list-quality-scorecard/SKILL.md) | missing_resources | partial | review_required |
| [google-maps-list-builder](../skills-library/local-prospecting/google-maps-list-builder/SKILL.md) | external_access_required | partial | review_required |
| [ab-test-setup](../skills-library/measurement-testing/ab-test-setup/SKILL.md) | installation_pointer | none | review_required |
| [analytics-tracking](../skills-library/measurement-testing/analytics-tracking/SKILL.md) | installation_pointer | none | review_required |
| [Outbound Analyst](../skills-library/measurement-testing/outbound-analyst/SKILL.md) | local_complete | complete | review_required |
| [lead-magnet-brainstorm](../skills-library/offer/lead-magnet-brainstorm/SKILL.md) | local_complete | complete | review_required |
| [cold-email-kickoff](../skills-library/onboarding/cold-email-kickoff/SKILL.md) | missing_resources | partial | review_required |
| [cold-email-starter-kit](../skills-library/onboarding/cold-email-starter-kit/SKILL.md) | missing_resources | partial | review_required |
| [cold-email-weekly-rhythm](../skills-library/operations/cold-email-weekly-rhythm/SKILL.md) | missing_resources | partial | review_required |
| [revops](../skills-library/operations/revops/SKILL.md) | local_complete | complete | review_required |
| [AI Team Ops](../skills-library/operations/team-ops/SKILL.md) | missing_resources | partial | review_required |
| [experiment-design](../skills-library/optimization/experiment-design/SKILL.md) | local_complete | complete | review_required |
| [Ad Creative](../skills-library/paid-distribution/ad-creative/SKILL.md) | installation_pointer | none | review_required |
| [paid-ads](../skills-library/paid-distribution/paid-ads/SKILL.md) | installation_pointer | none | review_required |
| [linkedin-ads](../skills-library/paid-distribution/the-linkedin-ads-strategist/SKILL.md) | missing_resources | partial | review_required |
| [ai-personalization-prompts](../skills-library/personalization/ai-personalization-prompts/SKILL.md) | missing_resources | partial | review_required |
| [campaign-angle-finder](../skills-library/personalization/campaign-angle-finder/SKILL.md) | local_complete | complete | review_required |
| [deep-company-analyser](../skills-library/personalization/deep-company-analyser/SKILL.md) | local_complete | complete | review_required |
| [FULL OUTREACH](../skills-library/personalization/full-outreach/SKILL.md) | installation_pointer | none | review_required |
| [pain-identifier](../skills-library/personalization/pain-identifier/SKILL.md) | local_complete | complete | review_required |
| [persona-insights-analysis](../skills-library/personalization/persona-insights-analysis/SKILL.md) | local_complete | complete | review_required |
| [personalization-6-buckets](../skills-library/personalization/personalization-6-buckets/SKILL.md) | local_complete | complete | review_required |
| [personalization-hooks](../skills-library/personalization/personalization-hooks/SKILL.md) | local_complete | complete | review_required |
| [personalization-subagent-pattern](../skills-library/personalization/personalization-subagent-pattern/SKILL.md) | local_tools_required | partial | review_required |
| [dream-100](../skills-library/prospecting/dream-100-prospecting/SKILL.md) | external_access_required | partial | review_required |
| [icp-onboarding](../skills-library/qualification/icp-onboarding/SKILL.md) | missing_resources | partial | review_required |
| [icp-prompt-builder](../skills-library/qualification/icp-prompt-builder/SKILL.md) | local_tools_required | partial | review_required |
| [competitor-analysis](../skills-library/research/competitor-analysis/SKILL.md) | external_access_required | partial | review_required |
| [Lead Dossier Skill](../skills-library/research/lead-dossier/SKILL.md) | missing_resources | partial | review_required |
| [prospect-roi-calculator](../skills-library/sales-enablement/prospect-roi-calculator/SKILL.md) | missing_resources | partial | review_required |
| [enrich-and-research](../skills-library/sales-prospecting/enrich-and-research-account/SKILL.md) | missing_resources | partial | review_required |
| [enterprise-account-research](../skills-library/sales-prospecting/enterprise-account-research/SKILL.md) | missing_resources | partial | review_required |
| [FULL PROSPECTING](../skills-library/sales-prospecting/full-prospecting/SKILL.md) | installation_pointer | none | review_required |
| [outbound-campaign-architect](../skills-library/sales-prospecting/outbound-campaign-architect/SKILL.md) | local_complete | complete | review_required |
| [AI Sales Pipeline](../skills-library/sales-prospecting/sales-pipeline/SKILL.md) | missing_resources | partial | review_required |
| [cold-email](../skills-library/sales-prospecting/the-cold-email-strategist/SKILL.md) | missing_resources | partial | review_required |
| [bridgebound-firmographic-15](../skills-library/sales-triggers/bridgebound-firmographic-15/SKILL.md) | local_complete | complete | review_required |
| [bridgebound-in-market-20](../skills-library/sales-triggers/bridgebound-in-market-20/SKILL.md) | local_complete | complete | review_required |
| [bridgebound-relationship-39](../skills-library/sales-triggers/bridgebound-relationship-39/SKILL.md) | local_complete | complete | review_required |
| [bridgebound-symptoms-11](../skills-library/sales-triggers/bridgebound-symptoms-11/SKILL.md) | local_complete | complete | review_required |
| [inbound-triggers-30](../skills-library/sales-triggers/inbound-triggers-30/SKILL.md) | local_complete | complete | review_required |
| [signal-sourcer](../skills-library/sales-triggers/intent-signal-analyzer/SKILL.md) | missing_resources | partial | review_required |
| [news-led-outbound](../skills-library/sales-triggers/news-led-outbound/SKILL.md) | missing_resources | partial | review_required |
| [outbound-triggers-6](../skills-library/sales-triggers/outbound-triggers-6/SKILL.md) | local_complete | complete | review_required |
| [score-and-tier](../skills-library/sales-triggers/score-and-tier-accounts/SKILL.md) | missing_resources | partial | review_required |
| [spot-companies-hiring-to-solve-specific-problems](../skills-library/sales-triggers/spot-companies-hiring-for-specific-problems/SKILL.md) | missing_resources | partial | review_required |
| [spot-companies-using-specific-tech-stack](../skills-library/sales-triggers/spot-companies-using-specific-tech-stack/SKILL.md) | missing_resources | partial | review_required |
| [spot-companies-and-people-with-active-pain-points](../skills-library/sales-triggers/spot-companies-with-active-pain-points/SKILL.md) | missing_resources | partial | review_required |
| [spot-people-changing-jobs](../skills-library/sales-triggers/spot-people-changing-jobs/SKILL.md) | missing_resources | partial | review_required |
| [trigger-finder](../skills-library/sales-triggers/trigger-finder/SKILL.md) | local_complete | complete | review_required |
| [Cal.com Automation](../skills-library/sdr-tools/cal-com-automation/SKILL.md) | installation_pointer | none | review_required |
| [Calendly Automation](../skills-library/sdr-tools/calendly-automation/SKILL.md) | installation_pointer | none | review_required |
| [Close Automation](../skills-library/sdr-tools/close-automation/SKILL.md) | installation_pointer | none | review_required |
| [cold-call-scripts](../skills-library/sdr-tools/cold-call-scripts/SKILL.md) | local_complete | complete | review_required |
| [email-metrics-benchmarks](../skills-library/sdr-tools/email-metrics-benchmarks/SKILL.md) | local_complete | complete | review_required |
| [FULL CRM](../skills-library/sdr-tools/full-crm/SKILL.md) | installation_pointer | none | review_required |
| [FULL SEQUENCE](../skills-library/sdr-tools/full-sequence/SKILL.md) | installation_pointer | none | review_required |
| [HubSpot Automation](../skills-library/sdr-tools/hubspot-automation/SKILL.md) | installation_pointer | none | review_required |
| [Pipedrive Automation](../skills-library/sdr-tools/pipedrive-automation/SKILL.md) | installation_pointer | none | review_required |
| [Salesforce Automation](../skills-library/sdr-tools/salesforce-automation/SKILL.md) | installation_pointer | none | review_required |
| [sdr-outbound-rules](../skills-library/sdr-tools/sdr-outbound-rules/SKILL.md) | local_complete | complete | review_required |
| [Differential Review](../skills-library/security/differential-review/SKILL.md) | installation_pointer | none | review_required |
| [Static Analysis](../skills-library/security/static-analysis/SKILL.md) | installation_pointer | none | review_required |
| [Variant Analysis](../skills-library/security/variant-analysis/SKILL.md) | installation_pointer | none | review_required |
| [smartlead-api](../skills-library/smartlead/smartlead-api/SKILL.md) | external_access_required | partial | review_required |
| [smartlead-campaign-upload-public](../skills-library/smartlead/smartlead-campaign-upload-public/SKILL.md) | missing_resources | partial | review_required |
| [smartlead-inbox-manager](../skills-library/smartlead/smartlead-inbox-manager/SKILL.md) | missing_resources | partial | review_required |
| [smartlead-reply-agent](../skills-library/smartlead/smartlead-reply-agent/SKILL.md) | missing_resources | partial | review_required |
| [track-smartlead-reply](../skills-library/smartlead/track-smartlead-reply/SKILL.md) | missing_resources | partial | review_required |
| [competitor-engagers](../skills-library/social-prospecting/competitor-engagers/SKILL.md) | missing_resources | partial | review_required |
| [linkedin-engager-icp](../skills-library/social-prospecting/linkedin-engager-icp/SKILL.md) | missing_resources | partial | review_required |
| [social-signal-campaign](../skills-library/social-prospecting/social-signal-campaign/SKILL.md) | missing_resources | partial | review_required |
| [launch-strategy](../skills-library/strategy-monetization/launch-strategy/SKILL.md) | installation_pointer | none | review_required |
| [marketing-ideas](../skills-library/strategy-monetization/marketing-ideas/SKILL.md) | local_complete | complete | review_required |
| [marketing-psychology](../skills-library/strategy-monetization/marketing-psychology/SKILL.md) | local_complete | complete | review_required |
| [pricing-strategy](../skills-library/strategy-monetization/pricing-strategy/SKILL.md) | installation_pointer | none | review_required |
| [product-marketing-context](../skills-library/strategy-monetization/product-marketing-context/SKILL.md) | installation_pointer | none | review_required |
| [AI Sales Playbook — Value-Based Pricing & Deal Upselling](../skills-library/strategy-monetization/sales-playbook/SKILL.md) | missing_resources | partial | review_required |
