---
name: news-led-outbound
description: Turn a Google News search or RSS feed into an ICP-qualified outbound prospect list by extracting articles, resolving the companies behind the news, applying account-level ICP filters, finding relevant people, enriching and validating work emails, and returning reviewable HTML and CSV outputs. Use for news-led outbound, funding-signal prospecting, trigger-based lead generation, Google News list building, and campaigns that need verified contacts sourced from recent company news.
---

# News-Led Outbound

Build a verified people list from Google News signals while minimizing cost and avoiding publisher/company confusion.

## Intake

If the user has not supplied both inputs, ask exactly these questions together:

1. What Google News URL should I use?
2. What is your ICP?

Treat the ICP response as the source of truth for company filters, exclusions, geography, size/stage, target roles/titles, seniority, and maximum people per company. If target people are omitted, default to founders/CEOs for recently funded startups and state the assumption. Do not ask additional questions unless execution would otherwise be unsafe or impossible.

## Required skills

Before execution:

- Read the installed `deepline-agent-light` skill for fast Serper + `openai/gpt-5.4-mini` research, mandatory first-20 HTML output, and dollar-cost reporting.
- Read the installed `deepline-gtm` skill plus `finding-companies-and-contacts.md` and `enriching-and-researching.md` for provider contracts, direct SDK execution, email waterfalls, validation, billing gates, persistence, and session sharing.
- Read `writing-outreach.md` only when generating personalization or copy.

## Workflow

### 1. Normalize and extract the news feed

1. Accept a Google News search or RSS URL.
2. Convert a search URL to its `/rss/search` equivalent while preserving query, locale, country, and `when:` filters.
3. Download and parse the feed into durable source rows containing at least article title, Google News URL, publisher, publication date, and row ID.
4. Preserve every source row. Never overwrite the source file.

### 2. Resolve the company behind each article

1. Use `deepline-agent-light`: Serper for evidence and GPT-5.4 Mini for structured extraction.
2. Identify the company experiencing the news event, never the publisher, reporter, investor, advisor, or unrelated namesake.
3. Verify the canonical company domain with official-site evidence plus evidence connecting that company to the article event.
4. Leave company/domain blank when unsupported.
5. Deduplicate by normalized company domain before downstream research, then map results back to article rows.

### 3. Apply ICP filters before people enrichment

1. Translate the user's ICP into explicit hard filters, soft filters, and exclusions.
2. Evaluate each unique company against the ICP using bounded Serper evidence plus GPT-5.4 Mini structured output.
3. Return `icp_match`, `icp_tier`, `icp_reason`, and evidence URLs.
4. Drop hard-filter failures before people/email calls. Keep soft-filter uncertainty visible rather than guessing.

### 4. Find relevant people

1. Find only people whose current role matches the requested title/function and seniority at the exact qualified company.
2. Prefer company-first discovery. Verify current company, current title, full name, and standard LinkedIn `/in/` URL.
3. Exclude former employees, investors, advisors, similarly named people, and adjacent titles that do not satisfy the ICP.
4. Respect the requested maximum people per company; default to two.
5. Leave missing people slots blank.

### 5. Enrich and validate work emails

1. Deduplicate people by normalized name + company domain or LinkedIn URL.
2. Use the live, cost-aware Deepline work-email waterfall described by `deepline-gtm`; inspect current tool contracts and pricing before execution.
3. Require founder/person identity plus company domain or a verified LinkedIn URL before lookup.
4. Reject email/company-domain mismatches.
5. Independently validate recovered emails. Keep `valid`, `catch_all`, `invalid`, `unknown`, and `not_found` distinct.
6. Treat only `valid` as send-ready. Mark `catch_all` as send-with-caution; hold or drop invalid/unknown results.

### 6. Optional personalization and campaign handoff

Only generate personalization when requested. Inspect the destination campaign's live merge fields and copy before creating columns. Match its actual variables exactly. Never upload leads, change campaign settings, or activate a campaign unless the user explicitly requests that external action.

## Execution and speed

- Create a descriptive project-local directory under `deepline/data/`.
- Use local Deepline SDK scripts for row work; do not use broken batch enrichment commands.
- Persist row state after each batch and skip completed keys on resume.
- Run independent research concurrently, starting at four rows and increasing to eight only when providers remain healthy.
- Cache company, person, and email results across duplicate articles.
- Keep Serper result counts and GPT context bounded.
- Honor `retryAfterMs` and back off on 429, timeout, and transient 5xx failures.
- Send concise progress updates at least every 60 seconds.

## Paid-run checkpoints

1. Run one exact end-to-end source-row pilot.
2. Show the real result, providers, observed behavior, projected first-20 cost, and a spend cap using the approval format required by `deepline-gtm`.
3. Obtain explicit approval.
4. Run the first 20 source rows, or all rows when fewer than 20 exist.
5. Stop after the first 20 until the user approves the remainder.

## Required output

Always return:

- A clickable HTML table showing the first 20 final people rows.
- A matching CSV.
- One row per person with article signal, company, domain, ICP decision, full name, job title, LinkedIn URL, work email, email validation status, evidence, and recommended action.
- Coverage counts for articles, unique companies, ICP-qualified companies, people found, valid emails, catch-all emails, missing values, and errors.
- Total credits and approximate dollars.
- `Dollar cost per row: $X.XXXX`, calculated from the actual charge divided by processed source rows.
- Projected cost for the remainder.

Keep unresolved rows visible with blank fields and reasons. Do not claim an estimate is an exact charge.

## Quality gates

- Preserve lineage from person → company → article.
- Require official-domain evidence before company qualification.
- Require current-company and title evidence before person acceptance.
- Require independent deliverability validation before marking an email send-ready.
- Validate source/final row counts, duplicate keys, malformed domains, malformed LinkedIn URLs, email-domain mismatch, and missing evidence before delivery.
