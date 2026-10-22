# GTM Skills Hub

Recommendations are inactive reference material. The hub performs discovery, planning, and review checks only.

## Fictional SaaS demonstration

Sample artifacts are authored fictional examples, not prospect research, measured results, enrichment, or imported skill execution.

Sample inputs: {"fictional": true, "company_name": "Example HarborOps", "offer": "Fictional support-workflow software that organizes handoffs between support and operations.", "target_segment": "B2B software businesses (fictional planning choice)", "target_geography": "US", "company_size_min": 201, "company_size_max": 1000, "target_roles": \["VP Operations", "Head of Customer Support"\], "differentiator": "Hypothesis: clearer ownership of support-to-operations handoffs.", "channels": \["email drafts only"\], "goals": "Learn whether the fictional problem and buyer-role hypotheses are coherent.", "volume": 50}

## Discovery results



Recommendations are inactive reference material. The hub performs discovery, planning, and review checks only.

Request: Help me build an outbound prospecting strategy for a fictional B2B SaaS company targeting US mid-market businesses.

Intent: outbound

### Score 81.722: outbound-campaign-architect

`skill-97bcd9638db9` · sales-prospecting · inactive

Designs high-performance outbound sequences based on ICP, available channels, and empirical lemlist data from hundreds of thousands of campaigns. Use this skill whenever the user wants to build, design, or optimize an outbound sequence, campaign, or cadence — whether they say "create a sequence", "build a campaign", "what steps should I use", "how should I structure my outreach", or "help me reach out to X". Also trigger when the user mentions an ICP + a goal (e.g. "I want to book meetings with VP Sales at Series B SaaS"). Always use this skill before any sequence is written.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/sales-prospecting/outbound-campaign-architect/SKILL.md`

Selection reasons: List building and research: +10 task-association points from catalog subject/category. Outbound campaign strategy: +64 task-association points from catalog subject/category (primary intent). Metadata evidence: outbound, prospecting, saas (BM25 relevance, capped at 18 points).
Input evidence: ## Step 1 — Gather inputs / Ask the user for the following in a single message. Don't ask one by one.
Service mentions: lemlist
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: FULL SEQUENCE (skill-01735edc36e5); smartlead-campaign-upload-public (skill-0b1372bed580); automated-campaign-full-v1 (skill-b3246af31b73); auto-research-public (skill-ef037bb1b63c)

### Score 66.665: cold-email

`skill-6dd86c3ee0f3` · sales-prospecting · inactive

Expert cold email strategist for B2B outbound campaigns. Use when the user asks about cold email writing, email sequences, email deliverability, domain warmup, SPF/DKIM/DMARC setup, email personalization, cold email templates, email copywriting frameworks, email compliance (CAN-SPAM, GDPR), bounce management, inbox placement, email infrastructure, sequencing tools (Instantly, Smartlead, Lemlist), or cold outreach strategy. Also triggers on "cold email", "email sequence", "deliverability", "warmup", "SPF", "DKIM", "DMARC", "bounce rate", "spam", "inbox placement", "email template", "follow-up email", "outbound email", "Instantly", "Smartlead", "email copy", "subject line", "personalization". Do NOT use for marketing emails or newsletters.

Quality: **missing_dependencies**. Codex: **adaptation_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/sales-prospecting/the-cold-email-strategist/SKILL.md`

Selection reasons: List building and research: +10 task-association points from catalog subject/category. Outbound campaign strategy: +52 task-association points from catalog subject/category (primary intent). Metadata evidence: b2b, outbound, prospecting, strategy (BM25 relevance, capped at 18 points). Documentation adjustment -3: missing_dependencies; no execution approval implied.
Input evidence: --&gt; Route to **follow-up**. Ask for Email 1 copy. Draft Email 2 with different value prop, same thread.
Service mentions: Smartlead, ColdIQ, Instantly, lemlist
Missing companions: None detected.
Unresolved external paths: {SKILL_BASE}/.claude/skills/atl-messaging/SKILL.md, {SKILL_BASE}/.claude/skills/btl-messaging/SKILL.md, {SKILL_BASE}/.claude/skills/copywriting/SKILL.md, {SKILL_BASE}/.claude/skills/email-infra/SKILL.md, {SKILL_BASE}/.claude/skills/first-touch/SKILL.md, {SKILL_BASE}/.claude/skills/follow-up/SKILL.md, {SKILL_BASE}/.claude/skills/personalization/SKILL.md, {SKILL_BASE}/.claude/skills/re-engagement/SKILL.md, {SKILL_BASE}/.claude/skills/subject-lines/SKILL.md, {SKILL_BASE}/.claude/skills/{sub-skill}/SKILL.md, {SKILL_BASE}/resources/, {SKILL_BASE}/resources/examples/sequencing-tools.md, {SKILL_BASE}/resources/frameworks/atl-btl-messaging.md, {SKILL_BASE}/resources/frameworks/cold-email-mastery.md, {SKILL_BASE}/resources/frameworks/copywriting/coldiq-playbook.md, {SKILL_BASE}/resources/frameworks/copywriting/copywriting-ecom-playbook.md, {SKILL_BASE}/resources/frameworks/copywriting/copywriting-frameworks.md, {SKILL_BASE}/resources/frameworks/copywriting/copywriting-principles.md, {SKILL_BASE}/resources/frameworks/copywriting/copywriting-sequences.md, {SKILL_BASE}/resources/frameworks/deliverability-guide.md, {SKILL_BASE}/resources/frameworks/email-infra/email-infra-guide.md, {SKILL_BASE}/resources/frameworks/email-infra/email-infra-step-by-step.md, {SKILL_BASE}/resources/frameworks/email-infra/email-infra-troubleshooting.md, {SKILL_BASE}/resources/frameworks/writing-frameworks.md, {SKILL_BASE}/resources/prompts/personalization-prompts.md, {SKILL_BASE}/resources/templates/campaign-playbooks.md, {SKILL_BASE}/resources/templates/email-templates-library.md
Tool/environment names: COLDIQ_API_KEY, mcp__coldiq__*, mcp__coldiq__enrich_person, mcp__coldiq__extract_post_engagement, mcp__coldiq__fetch_page_content, mcp__coldiq__find_emails, mcp__coldiq__find_signals, mcp__coldiq__verify_email
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: None cataloged.

### Score 62.978: campaign-copywriting

`skill-d966f033c77f` · copywriting · inactive

Creates cold email copy through a stepwise confirmation process. Use when writing email campaigns, given a campaign strategy document, website, or client context. Confirms direction at each step before outputting final copy.

Quality: **complete_reference**. Codex: **adaptation_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/copywriting/campaign-copywriting/SKILL.md`

Selection reasons: Outbound campaign strategy: +58 task-association points from catalog subject/category (primary intent). Metadata evidence: strategy (BM25 relevance, capped at 18 points). Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: ## Input Sources / Input: Our capabilities are: / 3. **Generate more on request** - If they ask for more ideas, provide them
Service mentions: Smartlead, Prospeo, lemlist
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: sdr-outbound-rules (skill-036098fe26fc); cold-call-scripts (skill-12f281253d9f); linkedin-sequence (skill-f21e330a0c98)

### Score 40.658: icp-definer

`skill-5adafea9f665` · gtm-strategy · inactive

Define and prioritize narrow Ideal Customer Profiles (ICPs) for outbound targeting. Use when asked "who should we target", "define ICP", "best customers for X", "outbound targeting", "who gets most value", "segment customers", "narrow audience", "prioritize accounts", "who should we reach out to", or "build me an outbound ICP". Always use this skill before building any list or writing any outreach.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/gtm-strategy/icp-definer/SKILL.md`

Selection reasons: Ideal customer profile: +32 task-association points from catalog subject/category. Metadata evidence: outbound, strategy, targeting (BM25 relevance, capped at 18 points).
Input evidence: ## Step 1 — Gather inputs / Ask for in a single message: / If truly blocked (no product info): ask for website URL or 2-3 best existing customers — those always reveal the real ICP faster than any framework.
Service mentions: HubSpot, Salesforce
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: persona-definer (skill-12d1c653c545); icp-onboarding (skill-49c12448cc30); icp-prompt-builder (skill-63e4d8e872ec)

### Score 35.46: niche-data-finder

`skill-448b79c8813c` · list-building · inactive

Discover 3–5 high-quality, complementary B2B data sources with strong buying intent signals for a specific industry, solution, or target market. Use when asked "find data sources for \[vertical\]", "where can I find companies that \[characteristic\]", "how do I build a list of \[target\]", "best sources for \[industry\] leads", "alternatives to LinkedIn for prospecting", "where to find companies with \[signal\]", or "data sources for \[use case\]". Do NOT use for individual contact data, email verification, or CRM/tool functionality questions.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/list-building/niche-data-finder/SKILL.md`

Selection reasons: List building and research: +29 task-association points from catalog subject/category. Metadata evidence: b2b, market, prospecting (BM25 relevance, capped at 18 points).
Input evidence: No reliable input section extracted; inspect the original reference.
Service mentions: Salesforce
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: lead-research-assistant (skill-228bff20bba8); lead-sources-guide (skill-44c6edd6415e); list-building (skill-b8dda3fe8844); FULL PROSPECTING (skill-c9ce53a035de)

Review the inactive references and their evidence.

Overlapping variants may be deferred; no resources are removed. Use JSON to inspect complete evidence and deferred IDs.


## Generated workflow



Recommendations are inactive reference material. The hub performs discovery, planning, and review checks only.

Request: Help me build an outbound prospecting strategy for a fictional B2B SaaS company targeting US mid-market businesses.

**Plan only — no step executed.**

Missing information: planning budget and spend ceiling (no spending authorized); permitted evidence (fictional in this MVP); desired buying/hiring signals
Constraints: Mid-market has no assumed employee bounds: supply minimum and maximum.

## 1. Understand the market

Separate target companies, competitors, and evidence gaps.

Inputs: {"offer": "Fictional support-workflow software that organizes handoffs between support and operations.", "target_segment": "B2B software businesses (fictional planning choice)"}
Expected output: Market hypotheses and an evidence ledger
Quality checkpoint: Label assumptions; do not invent market facts.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Label assumptions; do not invent market facts. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: market-research-edp

`skill-47cf401cac59` · gtm-strategy · inactive

Comprehensive SaaS market research skill for identifying Existential Data Points (EDPs) — the critical metrics that transform a solution from nice-to-have to must-have. Use this skill whenever the user asks to research a SaaS market, identify outbound plays, find pain points for a category, analyze a vertical, or discover urgency triggers for outbound campaigns. Trigger on phrases like "research the \[X\] market", "find EDPs for \[X\]", "outbound play for \[category\]", "analyze \[SaaS\] market", "what's the pain in \[vertical\]", or any request to understand a SaaS category for sales/growth purposes. ALWAYS use this skill when the user is doing market research for outbound or sales enablement.

Quality: **complete_reference**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/gtm-strategy/market-research-edp/SKILL.md`

Selection reasons: Market research: +32 task-association points from catalog subject/category. Metadata evidence: market, outbound, saas, strategy (BM25 relevance, capped at 18 points). Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: Before starting the research, ask the user these questions in a single message (don't ask them one by one): / Once you have the inputs, announce your research plan briefly (2-3 lines) so the user knows what you're doing, then begin.
Service mentions: None detected; not proof of no requirements.
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: None cataloged.

## 2. Define the ICP

Define account-level inclusion and exclusion criteria.

Inputs: {"target_geography": "US", "target_segment": "B2B software businesses (fictional planning choice)", "company_size_min": 201, "company_size_max": 1000}
Expected output: ICP criteria table with unknowns and exclusions
Quality checkpoint: Check segment, geography, and size boundaries.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Check segment, geography, and size boundaries. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: icp-definer

`skill-5adafea9f665` · gtm-strategy · inactive

Define and prioritize narrow Ideal Customer Profiles (ICPs) for outbound targeting. Use when asked "who should we target", "define ICP", "best customers for X", "outbound targeting", "who gets most value", "segment customers", "narrow audience", "prioritize accounts", "who should we reach out to", or "build me an outbound ICP". Always use this skill before building any list or writing any outreach.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/gtm-strategy/icp-definer/SKILL.md`

Selection reasons: Ideal customer profile: +32 task-association points from catalog subject/category. Metadata evidence: outbound, strategy, targeting (BM25 relevance, capped at 18 points).
Input evidence: ## Step 1 — Gather inputs / Ask for in a single message: / If truly blocked (no product info): ask for website URL or 2-3 best existing customers — those always reveal the real ICP faster than any framework.
Service mentions: HubSpot, Salesforce
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: persona-definer (skill-12d1c653c545); icp-onboarding (skill-49c12448cc30); icp-prompt-builder (skill-63e4d8e872ec)

## 3. Choose buying and hiring signals

Define evidence and freshness requirements for signals.

Inputs: {"signals": null}
Expected output: Signal criteria, evidence fields, and freshness policy
Quality checkpoint: Hiring activity is a signal, not proof of purchase intent.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Hiring activity is a signal, not proof of purchase intent. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: trigger-finder

`skill-ed13cb5dccc2` · sales-triggers · inactive

Buying trigger analysis skill for outbound sales teams. Identifies and interprets trigger events (funding, hiring, tool changes, job changes, LinkedIn activity, M&amp;A, etc.) to help time outreach and sharpen messaging. Works in two modes: (1) Strategic — given an ICP, recommends the best triggers to activate and the right messaging angle for each; (2) Tactical — given a specific company or signal, explains how to exploit it right now. ALWAYS use this skill when the user mentions signals, triggers, buying intent, "right time to reach out", timing outreach, "they just raised", "they just hired", "they changed jobs", job postings, funding rounds, tech stack changes, LinkedIn activity, or any event-based prospecting. Use it even if the user just says "when should I reach out to X".

Quality: **complete_reference**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/sales-triggers/trigger-finder/SKILL.md`

Selection reasons: Buying signals: +29 task-association points from catalog subject/category. Metadata evidence: outbound, prospecting (BM25 relevance, capped at 18 points). Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: Read the user's input carefully. There are two modes: / If the input is ambiguous, ask one question: "Are you looking to build a trigger strategy for a segment, or react to a specific signal for one company?" / When working strategically, ask for: / When reacting to a specific signal, ask for (if not already given):
Service mentions: HubSpot, Salesforce, lemlist
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: linkedin-engager-icp (skill-2bb14f0095f2); social-signal-campaign (skill-58edcfb3832d); competitor-engagers (skill-5b7ed5c3d2b0); signal-sourcer (skill-5ce6c74e68b7); buying-signals-6 (skill-ed8ef0aeae87)

## 4. Plan account and contact sourcing

Choose permitted sources and preserve source lineage.

Inputs: {"target_segment": "B2B software businesses (fictional planning choice)", "target_geography": "US", "target_roles": \["VP Operations", "Head of Customer Support"\]}
Expected output: Account/contact sourcing specification
Quality checkpoint: Do not fabricate verified contacts or scrape live data.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Do not fabricate verified contacts or scrape live data. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: niche-data-finder

`skill-448b79c8813c` · list-building · inactive

Discover 3–5 high-quality, complementary B2B data sources with strong buying intent signals for a specific industry, solution, or target market. Use when asked "find data sources for \[vertical\]", "where can I find companies that \[characteristic\]", "how do I build a list of \[target\]", "best sources for \[industry\] leads", "alternatives to LinkedIn for prospecting", "where to find companies with \[signal\]", or "data sources for \[use case\]". Do NOT use for individual contact data, email verification, or CRM/tool functionality questions.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/list-building/niche-data-finder/SKILL.md`

Selection reasons: List building and research: +29 task-association points from catalog subject/category. Metadata evidence: b2b, market, prospecting (BM25 relevance, capped at 18 points).
Input evidence: No reliable input section extracted; inspect the original reference.
Service mentions: Salesforce
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: lead-research-assistant (skill-228bff20bba8); lead-sources-guide (skill-44c6edd6415e); list-building (skill-b8dda3fe8844); FULL PROSPECTING (skill-c9ce53a035de)

## 5. Plan enrichment

Specify required fields, provider constraints, and missing-data handling.

Inputs: {"target_roles": \["VP Operations", "Head of Customer Support"\], "budget": null}
Expected output: Enrichment field map and provider review checklist
Quality checkpoint: Compare provider cost, provenance, and evidence before access.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Compare provider cost, provenance, and evidence before access. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: enrich-accounts-with-contacts-and-emails

`skill-af59c6c9142d` · list-building · inactive

Enrich a list of company domains into account IDs, relevant contacts, and work emails. Use when the user has multiple accounts or domains and wants OpenFunnel to return account-level contact lists with email coverage.

Quality: **complete_reference**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/list-building/enrich-accounts-with-contacts-and-emails/SKILL.md`

Selection reasons: Account/contact enrichment: +32 task-association points from catalog subject/category. Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: 2. **Prefer the batch-first path.** For domain inputs, start with batch account enrichment. Then run fast people enrichment for each resolved account. Do not use deep enrichment unless the user explicitly asks for it. / Wait for user input. Then: / 2. If the call succeeds, tell the user a 6-digit verification code was sent and ask for it: / 3. Wait for user input. Then run \`bash "$SIGNUP" verify "&lt;user_email&gt;" "&lt;code&gt;"\`
Service mentions: OpenFunnel
Missing companions: None detected.
Unresolved external paths: ~/.agents/skills
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: enrich-and-research (skill-cbaa62204855); enterprise-account-research (skill-d815f012126a)

## 6. Validate data and emails

Define qualification, duplicate, and email-validation checks.

Inputs: {"company_size_min": 201, "company_size_max": 1000}
Expected output: Quality gates and held/rejected-row reasons
Quality checkpoint: Keep unknown, invalid, catch-all, and valid distinct; never guess emails.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: Keep unknown, invalid, catch-all, and valid distinct; never guess emails. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

- Separate preparation step **icp_fit**: Check country, industry, employee bounds, exclusions, and unknowns against the agreed ICP. Status: not executed; real execution requires approval.
- Separate preparation step **contact_data_quality**: Validate identifiers/required fields; flag duplicate contacts without merging or deleting. Status: not executed; real execution requires approval.
- Separate preparation step **email_verification**: Separate verification step: verify email status using a separately approved provider; hold unknown/invalid addresses. Status: not executed; real execution requires approval.

### Recommended reference: crm-duplicate-detector

`skill-69c1dfff9966` · growth-engineering · inactive

Detects, scores, and resolves duplicate contacts and company accounts in CRM systems. Use this skill whenever the user mentions duplicate records, dirty CRM data, double contacts, merged accounts, data quality issues, or asks to "clean up the CRM", "find duplicates", "deduplicate contacts", or "fix our HubSpot / Salesforce data". Accepts CSV exports, HubSpot MCP, or Salesforce MCP as input. Produces a scored duplicate report, a field-level merge plan, a bulk merge CSV, and prevention rules.

Quality: **complete_reference**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/growth-engineering/crm-duplicate-detector/SKILL.md`

Selection reasons: Data quality: +29 task-association points from catalog subject/category. Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: Accepts CSV exports, HubSpot MCP, or Salesforce MCP as input. Produces a scored / \| Missing \`id\` column \| Warn user — merge plan cannot be generated without record IDs. Ask for re-export with IDs. \|
Service mentions: Clay, HubSpot, Salesforce
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: pipeline-analysis (skill-3f781f0b8003); revops (skill-aafb5334ea89); FULL CRM (skill-be513055f70c); AI Sales Pipeline (skill-fe3ca6706680)

### Supporting reference: ms-verify-email

`skill-d06cd7adea6a` · deliverability · inactive

Verify existing email lists with MillionVerifier, identify mail providers and security gateways through DNS, and use LeadMagic only for risky results. Run a 20-email pilot with dollar costs and a full-run estimate before requesting approval.

Quality: **missing_dependencies**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/deliverability/ms-verify-email/SKILL.md`

Selection reasons: Email verification: +32 task-association points from catalog subject/category. Documentation adjustment -3: missing_dependencies; no execution approval implied.
Input evidence: ## Input and authorization / Infer the current file and email column from the conversation. Use the first 20 nonblank email rows in original order (or all if fewer), preserving original row IDs and duplicates. Report how blank inputs are treated. Do not select only easy addresses. Deduplicate provider requests by normalized address and DNS queries by domain, then map results to every original row. / The helper \`scripts/mv_dns.py --input &lt;csv&gt; --email-column &lt;column&gt; --out &lt;run-dir&gt; --limit 20\` performs this stage and stage 2, saving raw responses and checkpoints. It needs Python \`requests\` and \`dig\`. API keys stay in memory; the helper does not log request URLs. Inspect cached results before reuse; require matching email, live response, freshness appropriate to the task, and valid provenance. Reuse the same-session pilot when scaling instead of paying again. The helper's \`--approved-full\` f / Preserve provider order/model, evidence checks, schemas, cost targets, required first-20 preview and existing authorization rules. Speed changes authorize no new services, speculative fallback, repeated purchases, higher spend or outreach. Reuse pilot/completed results. Persist request intents, accepted IDs and effective-input/config fingerprints with one supervisor lock and atomic export writer. Reconcile uncertain submissions. Preserve source IDs, duplicates, errors and pending rows. Export ev
Service mentions: Deepline, MillionVerifier, LeadMagic
Missing companions: references/limit-execution.md, scripts/limit_runtime.py, scripts/mv_dns.py
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: email-deliverability-audit (skill-7d61bf781dd2); ms-cold-email-domain-health-check (skill-e546f8a2f5c4); ms-email-waterfall (skill-f4251cc2ef4b)

## 7. Develop messaging angles

Translate the offer and fictional evidence into draft messaging hypotheses.

Inputs: {"offer": "Fictional support-workflow software that organizes handoffs between support and operations.", "differentiator": "Hypothesis: clearer ownership of support-to-operations handoffs.", "proof": null}
Expected output: Messaging brief with evidence and assumptions
Quality checkpoint: No unsupported claims, invented results, or message sending.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: No unsupported claims, invented results, or message sending. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

- Separate preparation step **campaign_copy_review**: Human review of claims, evidence, personalization, suppression/opt-out requirements, and tone before any sending. Status: not executed; real execution requires approval.

### Recommended reference: campaign-angle-finder

`skill-e9ded2106354` · personalization · inactive

Analyzes a target persona and context to generate 3 distinct campaign angles for outbound sequences. Use this skill whenever the user wants to find the right angle for a campaign, asks "what angle should I use for this persona", "give me campaign ideas for this target", "how should I approach this audience", or provides a target and some context before writing emails. Always produces exactly 3 differentiated angles with rationale, campaign hook, and pain focus for each.

Quality: **complete_reference**. Codex: **compatible_unverified**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/personalization/campaign-angle-finder/SKILL.md`

Selection reasons: Personalization and copy: +32 task-association points from catalog subject/category. Metadata evidence: outbound (BM25 relevance, capped at 18 points). Documentation adjustment +3: complete_reference; no execution approval implied.
Input evidence: ## Phase 1 — Gather Context
Service mentions: None detected; not proof of no requirements.
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: None cataloged.

## 8. Design the sequence

Plan touchpoints, channels, and human review before execution.

Inputs: {"channels": \["email drafts only"\], "goals": "Learn whether the fictional problem and buyer-role hypotheses are coherent.", "volume": 50}
Expected output: Sequence outline with approval boundaries
Quality checkpoint: A plan does not authorize uploads, sending, or campaign activation.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: A plan does not authorize uploads, sending, or campaign activation. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

- Separate preparation step **human_external_action_approval**: Show exact recipients, copy, schedule, account scope, and costs; obtain human approval before any future upload or send. Status: not executed; real execution requires approval.

### Recommended reference: outbound-campaign-architect

`skill-97bcd9638db9` · sales-prospecting · inactive

Designs high-performance outbound sequences based on ICP, available channels, and empirical lemlist data from hundreds of thousands of campaigns. Use this skill whenever the user wants to build, design, or optimize an outbound sequence, campaign, or cadence — whether they say "create a sequence", "build a campaign", "what steps should I use", "how should I structure my outreach", or "help me reach out to X". Also trigger when the user mentions an ICP + a goal (e.g. "I want to book meetings with VP Sales at Series B SaaS"). Always use this skill before any sequence is written.

Quality: **requires_review**. Codex: **external_runtime_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/sales-prospecting/outbound-campaign-architect/SKILL.md`

Selection reasons: Outbound campaign strategy: +32 task-association points from catalog subject/category. Metadata evidence: outbound, prospecting, saas (BM25 relevance, capped at 18 points).
Input evidence: ## Step 1 — Gather inputs / Ask the user for the following in a single message. Don't ask one by one.
Service mentions: lemlist
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: FULL SEQUENCE (skill-01735edc36e5); smartlead-campaign-upload-public (skill-0b1372bed580); automated-campaign-full-v1 (skill-b3246af31b73); auto-research-public (skill-ef037bb1b63c)

## 9. Choose metrics and experiments

Define baselines, denominators, success criteria, and a single-variable test.

Inputs: {"goals": "Learn whether the fictional problem and buyer-role hypotheses are coherent.", "volume": 50}
Expected output: Metric dictionary and experiment/readback plan
Quality checkpoint: No claims of measured performance without actual approved data.
Fictional demonstration: Yes: an original paper/table exercise, not an imported skill run.
Real execution: Not available. Source/license/security/dependency review, approved tests, accounts/cost scope, and explicit action approval are required.
Status: not executed.

Risks/limitations: No claims of measured performance without actual approved data. Planning template is original hub logic, not execution of the linked skill. Reference for review only; execution not approved or tested. License/provenance: needs_review.

### Recommended reference: Outbound Analyst

`skill-e56a2de19d92` · measurement-testing · inactive

Give a clear, honest verdict on outreach stats — not "it depends." Every metric has a benchmark. Pull the right one, deliver the verdict, explain the root cause, and give 1–2 concrete fixes. No padding.

Quality: **requires_review**. Codex: **adaptation_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/measurement-testing/outbound-analyst/SKILL.md`

Selection reasons: Campaign analytics: +32 task-association points from catalog subject/category. Metadata evidence: outbound (BM25 relevance, capped at 18 points).
Input evidence: No reliable input section extracted; inspect the original reference.
Service mentions: lemlist
Missing companions: None detected.
Unresolved external paths: None detected.
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: analytics-tracking (skill-0e8a1af8b0c8); positive-reply-scoring (skill-6405effa0aa4); closed-loop-analytics-upgrade (skill-64b57d48a3f9); experiment-design (skill-764451ec2f90); ab-test-setup (skill-d49bfce1016a)

### Supporting reference: experiment-design

`skill-764451ec2f90` · optimization · inactive

Framework for running single-variable cold email experiments. Defines experiment types (list-only, copy-only, combined), confidence weighting, minimum sample sizes, and success criteria. Use when the user wants to improve a campaign, test a new list vs old one, or compare copy variants. Prevents the #1 learning-loop mistake — changing list + copy + offer at once and losing all signal.

Quality: **missing_dependencies**. Codex: **adaptation_required**. License: **needs_review**.
Readiness: Reference for review only; execution not approved or tested.
Reference: `skills-library/optimization/experiment-design/SKILL.md`

Selection reasons: Controlled experiments: +32 task-association points from catalog subject/category. Documentation adjustment -3: missing_dependencies; no execution approval implied.
Input evidence: No reliable input section extracted; inspect the original reference.
Service mentions: Smartlead, Prospeo, Instantly
Missing companions: references/example-experiments/, references/sample-size-calculator.md
Unresolved external paths: ~/cold-email-ai-skills/profiles/
Tool/environment names: See full JSON for runtime-tool evidence.
Not connected by this hub; mentions may be optional or examples.
Alternatives/complements: analytics-tracking (skill-0e8a1af8b0c8); positive-reply-scoring (skill-6405effa0aa4); closed-loop-analytics-upgrade (skill-64b57d48a3f9); ab-test-setup (skill-d49bfce1016a); Outbound Analyst (skill-e56a2de19d92)

## Planning, preparing, and sending

{"planning": "Local planning only.", "preparing": "Proposed artifact and quality-check steps; not executed.", "sending": "Unsupported by this hub; requires separately reviewed tools and explicit human approval."}

## Eventual execution (separate approval)

1. Resolve missing inputs and provenance/license gaps.
2. Review companions, tool scopes, costs, and Codex adaptation.
3. Approve and run a fictional test in a separate execution task.
4. Explicitly approve a selected tested revision and any real external actions.


## Authored expected examples (not execution results)

- market: {"artifact": "Hypothesis ledger", "example": "Support/operations handoff friction is an invented hypothesis, not validated market research."}
- icp: {"artifact": "Sample fit table", "rows": \[{"name": "Example Cirrus", "domain": "cirrus.example", "country": "US", "employees": 520, "expected_fit": "Fit if business-model criteria are also satisfied"}, {"name": "Example Maple", "domain": "maple.example", "country": "Canada", "employees": 420, "expected_fit": "Not fit: geography"}, {"name": "Example Beacon", "domain": "beacon.example", "country": "US", "employees": null, "expected_fit": "Needs research: headcount"}\], "size_note": "201–1000 is an explicit fictional exercise bound, not a universal definition of mid-market."}
- signals: {"artifact": "Evidence policy", "example": "If a hiring signal is chosen, require a fictional posting date, role, and reason; never infer real hiring."}
- prospecting: {"artifact": "Source schema", "fields": \["row_id", "company", "domain", "geography", "employees", "source", "evidence_date"\]}
- enrichment: {"artifact": "Field map", "example": "role -&gt; proposed provider -&gt; evidence -&gt; review; leave missing data blank. No provider was called."}
- quality: {"artifact": "QC checklist", "checks": \["stable row IDs", "deduplicate only as a review signal", "geography and size boundaries", "hold unknown email validation states"\]}
- messaging: {"artifact": "Draft angle hypothesis", "example": "Could unclear support handoffs be relevant to this invented operations role? No performance claim or email was sent."}
- sequence: {"artifact": "Review-only outline", "steps": \["review relevance hypothesis", "draft value-oriented follow-up", "human review; stop before any sending"\]}
- analytics: {"artifact": "Metric contract", "example": "positive reply rate = independently classified positive replies / sent; no observed counts or results exist."}
