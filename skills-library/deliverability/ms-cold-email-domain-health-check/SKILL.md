---
name: ms-cold-email-domain-health-check
description: Audit every Smartlead sending address and domain, verify complete pagination, report trailing-seven-day sent, reply, positive-reply, and bounce statistics per domain, and flag domains below a 1% reply rate for optional deletion. Use when the user asks for Smartlead mailbox counts, domain performance, reply rates, deliverability, weekly cold-email statistics, underperforming domains, or confirmation that every address and domain was included.
---

# MS Cold Email Domain Health Check

Produce a complete Smartlead domain-performance audit. Never infer totals from the first API page.

## Run

1. Use your own Deepline connection with Smartlead read access. Consult current Smartlead provider documentation.
2. Run `deepline preflight --json`. Stop if authentication or the Smartlead connection is unavailable. Never print raw credential payloads.
3. Resolve the seven-day window in the user's timezone, including today and the previous six calendar days unless specified otherwise.
4. Describe `smartlead_list_email_accounts` and `smartlead_get_analytics_email_wise_health` with `deepline tools describe` before calling them. Follow current input schemas and pagination contracts.
5. Implement the read-only audit with those tools and the completeness gates below. No helper script is bundled with this public skill. Track page counts and coverage, and set `complete: true` only after every gate passes.

## Completeness gates

Do not report a successful audit unless the audit returns `complete: true`.

The audit must:

- paginate `smartlead_list_email_accounts` until a page contains fewer than the requested limit;
- paginate `smartlead_get_analytics_email_wise_health` with `full_data=true` until exhausted;
- count unique mailbox IDs and email addresses;
- count every unique domain, including Microsoft tenant domains;
- compare the inventory with analytics and list mailboxes missing from the selected period;
- reject repeated pages, malformed records, duplicate IDs, or a hit on the pagination safety limit.

An address absent from analytics is not necessarily missing from Smartlead; it can simply have no activity in the date window. Keep it in the inventory and give its domain zero activity when appropriate.

## Calculations

Aggregate raw counts before calculating rates. Never average mailbox percentages.

- Reply rate: `replied / sent * 100`
- Smartlead rate: `replied / unique_open_count * 100`
- Positive reply rate: `positive_replied / sent * 100`
- Bounce rate: `bounced / sent * 100`

Use `0%` when the denominator is zero and label the Smartlead rate separately.

## Response

State the exact date range, timezone, total addresses, total domains, and how many addresses had activity. Return every domain in one Markdown table with:

| Domain | Addresses | Active addresses | Sent | Replies | Reply rate | Smartlead rate | Positive replies | Positive reply rate | Bounces | Bounce rate |

Always include the reply rate (`replied / sent * 100`) in domain results, including filtered results and follow-up summaries. Sort domain results by sent volume descending, then reply rate descending, then domain name alphabetically. Use this order for both the table and the below-1% list. Add an overall row calculated from summed raw counts for the domains shown.

After the table:

- identify domains with a 100% or unusually high bounce rate;
- identify domains with no activity;
- distinguish sending domains from `onmicrosoft.com` tenant domains;
- explicitly confirm that all inventory pages and analytics pages were exhausted;
- recommend pausing any domain with catastrophic bouncing, but do not change Smartlead without explicit permission.
- add a plain-text section titled `Domains below 1% reply rate` containing every domain whose aggregate reply rate is strictly below 1%, including domains at 0% or with no sends;
- under each flagged domain, state its reply rate and address count, but do not print individual Smartlead email addresses;
- distinguish `onmicrosoft.com` tenant domains within this list and never silently exclude them;
- end by asking exactly: `Do you want me to delete these domains and all associated addresses from Smartlead?`;
- treat deletion as destructive: do not delete, pause, disconnect, or otherwise modify any domain or address unless the user explicitly confirms after seeing the exact domain list.

Do not expose API keys, passwords, or raw credential payloads.

A low reply rate is a review signal, not proof of spam placement. Consider sending volume, targeting, copy, and the reporting window before recommending replacement.

## Public version and credentials

Use your own authenticated accounts and configure required secrets through a secure credential manager or environment variables. Never paste API keys, passwords, session cookies, tokens, private customer data, or authenticated URLs into this skill, generated examples, logs, or shared exports. No credentials or account-specific configuration are included.
