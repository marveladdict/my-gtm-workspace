"""Original, reviewable task taxonomy and planning contracts (not skill instructions)."""

# Explicit associations supplement the coarse Phase 2 category tags. They describe
# intended subject matter, never tested capability or permission to run a skill.
CAPABILITIES = {
    'market': ('Market research', ['market research', 'competitive landscape', 'competitor research', 'market analysis'], ['research'], ['market-research-edp', 'competitor-finder', 'competitor-analysis']),
    'icp': ('Ideal customer profile', ['icp', 'ideal customer', 'best customer', 'target market', 'targeting', 'qualification', 'qualify', 'who should we target', 'which organizations should we target'], ['qualification'], ['icp-definer', 'icp-prompt-builder', 'icp-onboarding']),
    'persona': ('Buyer personas', ['persona', 'buyer profile', 'decision maker', 'target roles'], [], ['persona-definer', 'persona-insights-analysis']),
    'offer': ('Offer and positioning', ['offer development', 'value proposition', 'positioning', 'offer'], ['offer'], ['offer-definer', 'value-prop-lister', 'lead-magnet-brainstorm']),
    'hiring': ('Hiring signals', ['hiring', 'job posts', 'job openings', 'recruiting', 'hiring sales representatives'], [], ['spot-companies-hiring-for-specific-problems', 'trigger-finder', 'clay-buying-signals-5']),
    'signals': ('Buying signals', ['buying signals', 'intent signals', 'funding', 'series a', 'sales triggers'], ['sales-triggers'], ['buying-signals-6', 'trigger-finder', 'news-led-outbound']),
    'prospecting': ('List building and research', ['prospecting', 'prospect list', 'lead list', 'list building', 'find companies', 'find contacts', 'account research', 'company research'], ['list-building', 'sales-prospecting', 'prospecting', 'local-prospecting'], ['lead-research-assistant', 'niche-data-finder', 'enrich-and-research-account']),
    'enrichment': ('Account/contact enrichment', ['enrich', 'enrichment', 'waterfall', 'append data', 'fill missing'], ['data-enrichment', 'email-enrichment'], ['enrich-accounts-with-contacts-and-emails', 'deepline-agent-light', 'ms-email-waterfall']),
    'clay': ('Clay workflows', ['clay', 'claygent'], ['clay-workflows'], ['the-clay-expert', 'clay-enrichment-9step', 'clay-buying-signals-5']),
    'quality': ('Data quality', ['data quality', 'deduplicate', 'deduplication', 'clean data', 'data validation', 'duplicate records', 'duplicate contacts'], ['list-qa'], ['list-quality-scorecard', 'crm-duplicate-detector']),
    'verification': ('Email verification', ['verify email', 'email verification', 'email validation', 'validate emails'], [], ['ms-verify-email', 'ms-email-waterfall']),
    'messaging': ('Personalization and copy', ['personalized', 'personalised', 'personalization', 'personalisation', 'messaging', 'cold email', 'copywriting'], ['personalization', 'copywriting'], ['campaign-angle-finder', 'campaign-copywriting', 'personalization-hooks']),
    'sequence': ('Outbound campaign strategy', ['outbound', 'campaign', 'sequence', 'outreach', 'cold email'], ['campaign-launch'], ['outbound-campaign-architect', 'campaign-copywriting', 'the-cold-email-strategist']),
    'deliverability': ('Deliverability', ['deliverability', 'spam', 'bounce', 'domain health', 'inbox placement'], ['deliverability'], ['email-deliverability-audit', 'deliverability-incident-response', 'ms-cold-email-domain-health-check']),
    'analytics': ('Campaign analytics', ['underperforming', 'underperform', 'campaign performance', 'analytics', 'reply rate', 'replies dropped', 'analyze why', 'analyse why', 'reporting'], ['analytics', 'measurement-testing'], ['outbound-analyst', 'positive-reply-scoring', 'closed-loop-analytics-upgrade']),
    'experiments': ('Controlled experiments', ['experiment', 'ab test', 'a/b test', 'hypothesis'], ['optimization', 'measurement-testing'], ['experiment-design', 'ab-test-setup']),
    'service': ('Freelance service design', ['service package', 'service packaging', 'gtm service', 'freelance', 'freelancing', 'agency', 'proposal', 'client delivery'], [], ['offer-definer', 'sales-playbook', 'pricing-strategy', 'cold-email-kickoff']),
    'pricing': ('Pricing', ['pricing', 'price a service', 'what should i charge', 'monetization'], ['strategy-monetization'], ['pricing-strategy', 'sales-playbook', 'offer-definer']),
    'crm': ('CRM operations and synchronization', ['crm', 'synchronization', 'synchronisation', 'sync data', 'hubspot', 'salesforce', 'pipedrive', 'revops'], ['operations', 'sdr-tools'], ['revops', 'full-crm', 'crm-duplicate-detector']),
    'orchestration': ('Agent/workflow orchestration', ['orchestration', 'agent planning', 'agent team', 'automate', 'automation'], ['agent-orchestration'], ['agent-team', 'cold-email-kickoff', 'marketing-team']),
    'mcp': ('MCP fundamentals', ['mcp', 'tool server', 'model context protocol'], ['devops'], ['mcp-builder', 'skillport']),
    'content': ('Social content', ['linkedin growth', 'social content', 'content calendar', 'linkedin post', 'content planning'], ['content-ops', 'linkedin'], ['social-content', 'the-linkedin-creator', 'content-eval']),
    'paid': ('Paid distribution', ['paid ads', 'paid advertising', 'ad creative', 'linkedin ads'], ['paid-distribution'], ['paid-ads', 'ad-creative', 'the-linkedin-ads-strategist']),
    'development': ('Software reference', ['react', 'postgres', 'supabase', 'browser automation', 'authentication', 'skill creator'], ['development'], ['react-best-practices', 'supabase-postgres-best-practices', 'agent-browser']),
    'security': ('Security reference', ['security review', 'static analysis', 'vulnerability', 'differential review'], ['security'], ['static-analysis', 'differential-review']),
    'retention': ('Retention', ['retention', 'churn', 'renewal'], [], ['churn-prevention', 'closed-loop-analytics-upgrade']),
    'onboarding': ('Client onboarding', ['client discovery', 'client onboarding', 'kickoff'], ['onboarding'], ['cold-email-kickoff', 'icp-onboarding']),
}

# stage = title, capability, objective, required context fields, expected artifact, checkpoint
STAGES = {
    'market': ('Understand the market', 'market', 'Separate target companies, competitors, and evidence gaps.', ['offer', 'target_segment'], 'Market hypotheses and an evidence ledger', 'Label assumptions; do not invent market facts.'),
    'icp': ('Define the ICP', 'icp', 'Define account-level inclusion and exclusion criteria.', ['target_geography', 'target_segment', 'company_size_min', 'company_size_max'], 'ICP criteria table with unknowns and exclusions', 'Check segment, geography, and size boundaries.'),
    'persona': ('Choose buyer roles', 'persona', 'Map the ICP to roles and buying responsibilities.', ['offer', 'target_roles'], 'Buyer-role hypotheses with rationale', 'Separate company fit from person fit.'),
    'signals': ('Choose buying and hiring signals', 'signals', 'Define evidence and freshness requirements for signals.', ['signals'], 'Signal criteria, evidence fields, and freshness policy', 'Hiring activity is a signal, not proof of purchase intent.'),
    'prospecting': ('Plan account and contact sourcing', 'prospecting', 'Choose permitted sources and preserve source lineage.', ['target_segment', 'target_geography', 'target_roles'], 'Account/contact sourcing specification', 'Do not fabricate verified contacts or scrape live data.'),
    'enrichment': ('Plan enrichment', 'enrichment', 'Specify required fields, provider constraints, and missing-data handling.', ['target_roles', 'budget'], 'Enrichment field map and provider review checklist', 'Compare provider cost, provenance, and evidence before access.'),
    'quality': ('Validate data and emails', 'quality', 'Define qualification, duplicate, and email-validation checks.', ['company_size_min', 'company_size_max'], 'Quality gates and held/rejected-row reasons', 'Keep unknown, invalid, catch-all, and valid distinct; never guess emails.'),
    'messaging': ('Develop messaging angles', 'messaging', 'Translate the offer and fictional evidence into draft messaging hypotheses.', ['offer', 'differentiator', 'proof'], 'Messaging brief with evidence and assumptions', 'No unsupported claims, invented results, or message sending.'),
    'sequence': ('Design the sequence', 'sequence', 'Plan touchpoints, channels, and human review before execution.', ['channels', 'goals', 'volume'], 'Sequence outline with approval boundaries', 'A plan does not authorize uploads, sending, or campaign activation.'),
    'deliverability': ('Review deliverability prerequisites', 'deliverability', 'Define sender-health checks without accessing accounts.', ['channels'], 'Read-only deliverability review specification', 'No mailbox provisioning, domain purchases, or sender changes.'),
    'analytics': ('Choose metrics and experiments', 'analytics', 'Define baselines, denominators, success criteria, and a single-variable test.', ['goals', 'volume'], 'Metric dictionary and experiment/readback plan', 'No claims of measured performance without actual approved data.'),
    'offer': ('Define a service offer', 'offer', 'Translate client problems into scoped outcomes and exclusions.', ['offer', 'target_segment'], 'Service scope, deliverables, and exclusions', 'Distinguish a proposed offer from a validated commercial claim.'),
    'pricing': ('Plan pricing and proposal review', 'pricing', 'Outline pricing assumptions and open commercial questions.', ['budget', 'goals'], 'Pricing assumptions and original proposal-outline exercise', 'No dedicated proposal-writing skill is established; no quotes or commitments are sent.'),
    'onboarding': ('Plan client discovery and onboarding', 'onboarding', 'List intake questions, acceptance criteria, and handoff ownership.', ['target_segment', 'goals'], 'Fictional intake checklist and handoff plan', 'Do not ingest client data or connect accounts.'),
    'crm': ('Map CRM synchronization', 'crm', 'Specify fields, ownership, duplicate review, and rollback needs.', ['target_roles', 'goals'], 'CRM mapping and change-control proposal', 'No CRM writes, record merges, or live synchronization.'),
    'orchestration': ('Design orchestration boundaries', 'orchestration', 'Map steps, handoffs, retries, and permission checkpoints.', ['goals', 'budget'], 'Dependency/handoff graph for review', 'No agent spawning or execution of orchestrator instructions.'),
    'mcp': ('Review MCP fundamentals', 'mcp', 'Explain tool contracts, account scopes, and approval boundaries.', ['goals'], 'Tool-contract questions and a fictional scope checklist', 'An MCP install pointer is not a connected or reviewed tool.'),
    'content': ('Plan content', 'content', 'Map audience questions to draft content ideas.', ['target_segment', 'offer'], 'Fictional content outline and review checklist', 'No publishing, scraping, or account connection.'),
    'paid': ('Plan paid distribution', 'paid', 'Specify audience and creative hypotheses for human review.', ['target_segment', 'budget', 'goals'], 'Audience/creative brief with cost questions', 'No ad spending, audience upload, or campaign changes.'),
}

WORKFLOWS = {
    'outbound': ['market', 'icp', 'signals', 'prospecting', 'enrichment', 'quality', 'messaging', 'sequence', 'analytics'],
    'icp': ['market', 'icp', 'persona', 'offer'],
    'hiring': ['icp', 'signals', 'prospecting', 'quality'],
    'enrichment': ['icp', 'enrichment', 'quality', 'analytics'],
    'quality': ['quality', 'icp'],
    'analytics': ['analytics', 'deliverability', 'quality', 'messaging'],
    'service': ['onboarding', 'offer', 'pricing', 'orchestration', 'analytics'],
    'crm': ['onboarding', 'quality', 'crm', 'orchestration', 'analytics'],
    'deliverability': ['deliverability', 'quality', 'analytics'],
    'content': ['persona', 'content', 'analytics'],
    'mcp': ['mcp', 'orchestration'],
    'paid': ['icp', 'paid', 'analytics'],
}

CONTEXT_FIELDS = {
    'company_name': 'fictional company name', 'offer': 'product or service and problem solved',
    'target_segment': 'target industry/segment', 'target_geography': 'target country/region',
    'company_size_min': 'minimum employee count', 'company_size_max': 'maximum employee count',
    'target_roles': 'buyer roles', 'signals': 'desired buying/hiring signals',
    'budget': 'planning budget and spend ceiling (no spending authorized)',
    'differentiator': 'differentiation hypothesis', 'proof': 'permitted evidence (fictional in this MVP)',
    'channels': 'planned outreach channels', 'goals': 'success criteria', 'volume': 'proposed sample/volume',
}

GATES = [
    'source_provenance', 'license_and_usage_rights', 'dependencies_and_companions',
    'codex_compatibility', 'security_review', 'external_account_permissions',
    'cost_limits', 'fictional_test_results', 'explicit_activation_approval',
]
