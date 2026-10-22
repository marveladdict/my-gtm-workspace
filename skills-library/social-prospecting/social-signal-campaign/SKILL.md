---
name: social-signal-campaign
description: Find recent LinkedIn posts matching user-provided keywords or a Boolean query, scrape reactors and commenters, deduplicate people by normalized LinkedIn profile URL against current and previous engager lists, enrich profile geography with Deepline Agent Light, retain US/Canada/EU leads, enrich and validate work and personal emails, and upload eligible addresses to the configured Smartlead campaign. Use for recurring LinkedIn keyword-engager prospecting and campaign-loading runs where the monitored keywords are supplied at runtime.
---

# Social Signal Campaign

Run the workflow as a resumable, auditable pipeline. Never overwrite source data. Store intermediate state under `deepline/data/<run-slug>/` and user-facing CSV/HTML under `outputs/`.

## Required input

Before paid provider work, ask for `linkedin_post_keywords`: the keywords or Boolean query to monitor for LinkedIn post scraping.

If missing, ask exactly:

`What keywords or Boolean query do you want to monitor for LinkedIn post scraping?`

If the user provides a comma-separated or newline-separated keyword list, normalize it into an `OR` Boolean query. Quote multi-word terms, remove duplicates, and show the normalized query for confirmation before paid provider work. If the user provides a Boolean query, preserve it exactly after trimming whitespace.

## Defaults

- Window: previous 24 hours from execution time.
- Boolean query: supplied by the user at runtime. Do not invent or reuse a default query.
- Engagements: reactions and comments.
- Geography: United States, Canada, and the 27 EU member states only.
- Email eligibility: `valid` and `catch_all`; exclude `invalid`, `unknown`, blank, disposable, and role addresses unless the user overrides.
- Destination: Smartlead campaign name `MS_Program_Warm_V1`, expected campaign ID `3693859`, unless the user provides another destination.

Treat these as defaults that the user may override.

## Required companion instructions

Read these installed skills before paid provider work:

- `deepline-gtm/SKILL.md` and its enrichment/approval guidance.
- `deepline-agent-light/SKILL.md` for geography extraction.

Follow their pilot, cost, approval, persistence, evidence, and retry rules. Never claim 90% geography accuracy as guaranteed; target it, preserve evidence, and report measured coverage plus unresolved rows.

## Workflow

1. Create a timestamped run directory and record the query, UTC/local cutoff, provider contracts, campaign target, and source artifacts.
2. Discover live Deepline/Trigify tools for LinkedIn post keyword search. Search the exact user-provided Boolean query and paginate until the provider is exhausted or the user-approved cap is reached. Filter by actual post timestamp, not scrape time. Preserve post URL, author, text, timestamp, and matched term.
3. Scrape both reactors and commenters for every retained post. Preserve post URL and engagement type. A person who both reacted and commented remains one person with combined engagement types.
4. Normalize personal LinkedIn URLs before deduplication: lowercase host/path, remove query/fragment/trailing slash, normalize locale hosts to `www.linkedin.com`, and retain only `/in/<slug-or-id>`. Deduplicate the current run, then exclude URLs present in every prior engager CSV supplied by the user or found in the designated history directory. Report current raw, current unique, historical duplicates, and net-new counts.
5. Scrape the LinkedIn profile before geography classification. Use profile data as the primary source. Run Deepline Agent Light to return `location_raw`, `country`, `geo_eligible`, `geo_confidence`, `geo_evidence_url`, and `geo_note`. Use `null`, never a guess, when evidence is insufficient. Run the mandatory 20-row pilot and HTML review before full scale unless the user has explicitly approved full execution in the current request.
6. Keep only rows whose normalized country is United States, Canada, or an EU-27 member state. Use [references/data-contract.md](references/data-contract.md) for country normalization and fields.
7. Enrich work email and personal email separately with live Deepline providers. Validate every nonblank result. Preserve provider, status, evidence/date, and email type. Do not treat an enrichment provider's confidence as independent validation.
8. Build one lead record per unique email. A person may produce both one work and one personal lead. Deduplicate email addresses case-insensitively. Run `scripts/prepare_campaign_upload.py` to produce eligible, rejected, and batch JSON artifacts.
9. Resolve Smartlead campaigns live by exact name. If using the default destination, require `name == "MS_Program_Warm_V1"` and `id == 3693859`; stop on zero matches, multiple matches, or an ID mismatch. If the user overrides the campaign, resolve it live by exact name or ID and require explicit confirmation before upload.
10. Export campaign membership before writing and remove already-present emails. Push batches of at most 400. Persist each request and response. Respect Smartlead's 200-requests/minute limit and back off on 429 responses.
11. Export the target campaign after writing. Confirm membership by normalized email intersection, not only by the push response. Never delete or move leads from another campaign unless the user explicitly requests it.
12. Generate an HTML audit plus CSVs. Report counts and actual costs at every stage, including posts, engagements, unique profiles, historical duplicates, geography coverage, eligible countries, work/personal email results by validation status, addresses submitted, pushed, rejected, already present, and verified present afterward.

## Safety and integrity

- Treat scraping, enrichment, validation, and Smartlead writes as distinct stages with separate counts.
- Preserve source URL and provenance for every derived value.
- Never expose API keys in logs, scripts, artifacts, or responses.
- Never silently retry a stale batch file. Generate batches in a fresh run directory and mark completed batches in state.
- If a push partially fails, retry only the verified missing intersection after the rate window clears.
- Do not remove leads from a source/wrong campaign as part of normal upload. Obtain explicit user authorization first, then delete only the exact email intersection and verify original leads remain.

## Handoff

Always lead the final response and HTML audit with this exact four-metric summary:

- `Total cost: $X.XX` - actual incremental provider spend for the complete run, summed across post search, engager scraping, profile/geography work, email enrichment, and validation. Do not substitute a projection. If billing data is unavailable, write `unavailable` and explain why.
- `Contacts in eligible locations: N` - unique normalized LinkedIn profiles retained after the United States, Canada, and EU-27 filter, before expanding one person into multiple email records.
- `B2B emails sent to Smartlead: N` - unique work-email addresses newly added during this run and verified present in the selected Smartlead campaign by the post-upload export. Exclude already-present and failed addresses.
- `Personal emails sent to Smartlead: N` - unique personal-email addresses newly added during this run and verified present in the selected Smartlead campaign by the post-upload export. Exclude already-present and failed addresses.

Calculate the two Smartlead metrics by joining the verified post-upload email intersection back to `email_type`; do not infer them from submitted batch sizes or aggregate push responses. If one email appears under both types, use the type selected in the deduplicated upload record and count it once.

After the four metrics, return clickable links to the HTML audit and final CSV, the exact Smartlead campaign name/ID, unresolved/failed counts, the query used, and whether `catch_all` addresses were included. Include extra operational counts only after the required summary.
