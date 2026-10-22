---
name: linkedin-engager-icp
description: Track LinkedIn personal profile posts, scrape recent post engagers/commenters, enrich LinkedIn profile URLs, filter by ICP criteria, and send qualified leads to a Google Sheet. Use when the user provides one or more LinkedIn profile URLs to monitor, a target Google Sheet URL, and ICP filters such as seniority, function, company size, geography, or title keywords.
---

# LinkedIn Engager ICP

Use this skill to turn LinkedIn post engagement into a qualified lead list. The standard workflow is:

1. Pull recent posts from one or more LinkedIn personal profile URLs.
2. Keep only posts inside the requested freshness window.
3. Scrape reactors/commenters from those posts.
4. Deduplicate LinkedIn profile URLs.
5. Enrich profile-only data with Deepline/Wiza.
6. Filter against the user's ICP.
7. Send qualified rows to the user's Google Sheet.
8. Create an HTML preview as the default visualization.

## Required Inputs

Ask only for missing inputs:

- `linkedin_profile_urls`: one or more personal LinkedIn profile URLs to track.
- `google_sheet_url`: target Google Sheet URL.
- `icp_filters`: user-defined qualification criteria.

Useful optional inputs:

- `freshness_window`: default `24 hours`.
- `max_profile_urls`: default `100` unique engager profile URLs.
- `posts_limit_per_profile`: default `10`.
- `engagers_per_post`: default `100`.
- `sheet_columns`: default `Name | Last Name | Company Name | Job Title | Personal LinkedIn URL`.

## Default View

Always create a browser-friendly HTML preview in `outputs/` for tables and audits. Link or open this preview first. Also keep CSV artifacts for upload/paste and auditability. XLSX is optional and should not be the primary preview.

## Provider Path

Use Deepline as the default execution surface:

- Recent posts: `crustdata_v2_linkedin_posts`
- Post engagers: `prebuilt/linkedin-post-to-engagers`
- Profile enrichment: `wiza_reveal_person` with `enrichment_level: "none"`

Use profile-only enrichment unless the user explicitly asks for email or phone. Do not enrich emails/phones by default.

## Execution Workflow

### 1. Read GTM/Deepline Instructions

Before running providers, read the Deepline GTM skill and relevant docs if not already loaded in the turn:

- `deepline-gtm/SKILL.md`
- `deepline-gtm/enriching-and-researching.md`
- `deepline-gtm/recipes/deepline-plays.md` when composing plays or exporting runs

Respect the Deepline paid-action policy:

- Run a small pilot first.
- Share assumptions, CSV preview, scope, credit estimate/cap, and ask approval before full scale.
- Use bounded windows and caps.

### 2. Pull Recent Posts

Search recent personal profile posts with:

```bash
deepline tools execute crustdata_v2_linkedin_posts \
  --input '{"person_linkedin_url":"<profile_url>","limit":10,"post_types":"original","fields":"share_url,date_posted,text,total_reactions,total_comments"}' \
  --output-format json_file --no-preview
```

Notes:

- Do not pass both `page` and `limit` to this tool.
- For strict 24-hour filters, note that some providers expose only `date_posted`, not exact timestamps. Keep posts on the eligible calendar dates and disclose date-level granularity.
- If the profile post lookup returns reposts from other authors, keep only rows whose `actor_name` matches the tracked profile owner unless the user asks to include reposted content.

### 3. Scrape Engagers

For each eligible post URL:

```bash
deepline plays run prebuilt/linkedin-post-to-engagers \
  --input '{"post_url":"<post_url>","max_items":100}' --watch --json
```

Export result rows:

```bash
deepline runs export <run-id> --dataset result.rows --out <post_engagers.csv>
```

Merge outputs locally:

- Keep `/in/` personal LinkedIn URLs only.
- Exclude `/company/` URLs.
- Deduplicate by normalized LinkedIn URL.
- Stop at the user's `max_profile_urls`.

### 4. Enrich Profiles

Use Wiza profile-only enrichment through Deepline:

```bash
deepline enrich \
  --input <deduped_engagers.csv> \
  --output <wiza_profile.csv> \
  --name <task-slug>-wiza-profile \
  --all --no-open \
  --with '{"alias":"wiza_profile","tool":"wiza_reveal_person","payload":{"individual_reveal":{"profile_url":"{{linkedin_url}}"},"enrichment_level":"none"}}'
```

If a provider row fails, use successful rows and report the failed count. Retry failed rows only when the user asks or the failed row is likely important.

For full field access, export/query the runtime sheet as CSV. Deepline may flatten JSON columns to names like:

- `wiza_profile.name`
- `wiza_profile.title`
- `wiza_profile.company`
- `wiza_profile.company_size`
- `wiza_profile.company_size_range`
- `wiza_profile.company_domain`
- `wiza_profile.linkedin_profile_url`

### 5. Filter ICP

Apply the user's ICP literally. If they use the defaults from this workflow:

- Company size: `company_size > 100`
- Include titles matching CEO/founder:
  - `CEO`, `Chief Executive Officer`, `Founder`, `Co-Founder`, `Owner`, `President`
- Include senior GTM/function titles:
  - `CMO`, `CRO`, `Chief Revenue`, `Chief Marketing`, `Chief Sales`, `Chief Growth`, `Chief Commercial`, `Chief Customer`
  - senior title plus function: `VP`, `Head`, `Director`, `Chief` with `Marketing`, `Sales`, `Revenue`, `Growth`, `GTM`, `Go-To-Market`, `Commercial`, `Partnerships`, `Business Development`

Use the bundled script to produce CSV, qualified-only CSV, Google Sheets TSV, and HTML audit preview:

```bash
node ~/.codex/skills/linkedin-engager-icp/scripts/filter_icp_outputs.mjs \
  --input <wiza_runtime_rows.csv> \
  --out-prefix outputs/<task_slug> \
  --min-company-size 101 \
  --include-founder-ceo true \
  --functions "marketing,sales,revenue,growth,gtm,go-to-market,commercial,partnerships,business development"
```

### 6. Send to Google Sheets

Preferred if a Google Sheets connector is available: use it to update the existing sheet.

If no connector is available:

1. Open the Google Sheet in the in-app browser.
2. Prepare TSV with exactly the requested columns.
3. Click/select A1 or the first intended cell.
4. Paste the TSV.
5. Verify visually that rows landed.

Default Google Sheet columns:

```text
Name | Last Name | Company Name | Job Title | Personal LinkedIn URL
```

When writing to an existing sheet, clarify whether to append or replace if the user has not specified and the sheet already contains data. If the user says “send all ICP here” after a previous run, replacing the current result table is acceptable.

## Output Policy

Always deliver:

- Count of source engagers.
- Count enriched and failed.
- Count qualified.
- Google Sheet update status.
- Link to HTML preview in `outputs/`.
- Note any provider granularity or failed rows.

Keep local artifact naming predictable:

- `<slug>_engagers.csv`
- `<slug>_wiza_runtime_rows.csv`
- `<slug>_qualified_icp.csv`
- `<slug>_qualified_for_google_sheet.tsv`
- `<slug>_qualification_preview.html`
