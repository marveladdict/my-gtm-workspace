---
name: ms-email-waterfall
description: Find work emails through Deepline using the fixed QuickEnrich, Datagma, Findymail, and LeadMagic waterfall. Stop each contact at the first email found. Use when MS_Email_Waterfall or this provider sequence is requested.
---

# MS_Email_Waterfall

Find one work email per supplied person. Execute providers in this exact order, advancing only when the current provider returns no usable email:

| Order | Provider | Deepline operation |
| --- | --- | --- |
| 1 | QuickEnrich | `quickenrich_employee_email_enrich` |
| 2 | Datagma | `datagma_find_email` |
| 3 | Findymail | `findymail_find_from_name` |
| 4 | LeadMagic | `leadmagic_email_finder` |

## Inputs and setup

Use the person's first and last name and current company domain. Accept a CSV or individual contacts, preserving source columns and a stable row identifier. Use supplied LinkedIn URLs where an operation supports them. Recover missing identifiers from supplied context when practical; ask only for identity information that cannot be resolved reliably.

Use the installed `deepline-gtm` skill's enrichment and Play guidance for authentication, durable batch execution, billing inspection, and export. Describe all four operations with `deepline tools describe <operation>` before implementation; take current input schemas, output getters, and prices from those responses. Do not embed credentials or assume historical prices remain current.

Field mapping hints (confirm against live schemas): QuickEnrich uses `first_name`, `last_name`, `company_url`; Datagma accepts `firstName`, `lastName`, `companyDomain`; Findymail uses full `name` and `domain`; LeadMagic uses `first_name`, `last_name`, `domain`.

For batches, use or create a Deepline Play with this exact sequence and a durable result per row. Inspect a candidate prebuilt before adopting it; a waterfall with extra providers, another order, or additional paid validation does not match this skill. Follow the Deepline Play check/pilot/export workflow without changing this provider sequence.

## Stop and fallback rules

- Run provider calls sequentially for each contact. Different contacts may run concurrently. Never launch later providers speculatively for the same contact.
- A found result is a nonempty, syntactically plausible work email returned for the intended person/company, without an explicit invalid or undeliverable status. Read the declared email getter and preserve any provider verification status. A matched profile without an email is a miss.
- Stop immediately on the first found email; record its provider and skip every remaining provider. Do not add another provider or paid validation after a hit. A returned catch-all or unverified email still counts as found unless the user requested verified-only results; label its status accurately instead of claiming it is verified.
- Advance on a completed no-result response, an unusable email, or a clear identity/domain mismatch. Preserve the reason in the attempt trail.
- For async operations, wait or resume polling until terminal completion. A queued/running response is not a miss and must not trigger the next provider.
- Distinguish operational errors from misses. Use supported bounded retries for transient errors; if an error persists, mark the row blocked with its attempted provider instead of silently treating it as not found. Authentication, billing, and schema failures stop affected work for repair.
- If all four providers complete without a hit, return `not_found`. Do not generate permutations or introduce other providers unless the user changes the scope.
- On resume, reuse completed provider results and continue at the unfinished step. Do not repurchase earlier lookups or query later providers for rows already found.

Conceptual control flow:

```text
for each contact:
    for provider in [QuickEnrich, Datagma, Findymail, LeadMagic]:
        obtain the provider's terminal result
        if usable email found:
            save email, source, and verification status
            stop this contact's waterfall
        if operational error remains:
            save blocked state and stop affected work
    if every provider missed:
        save not_found
```


## Execution speed and durable progress

Target **100% of the confirmed available API request/token limit**. Use [references/limit-execution.md](references/limit-execution.md) and the tested scripts/limit_runtime.py scheduler for local workers. Replace fixed low concurrency with latency-sized capacity, separate replenished stage queues, persistent HTTP connections and live remaining/reset budgets. Keep batch barriers, human polling, billing reconciliation and full-file exports out of admission.

Resolve effective account/project/transport limits before labeling numeric settings confirmed. Share quota gates across all batches and operations in scope. Public provider limits and Deepline queue hints do not establish managed-account capacity. Unknown limits remain unconfirmed; tune bounded concurrency without inventing entitlements or measured speedups. Save limits.json and stage request/token utilization, concurrency, latency, throttles, cache reuse and backlog. Expose local resource ceilings when restrictive.

Preserve provider order/model, evidence checks, schemas, cost targets, required first-20 preview and existing authorization rules. Speed changes authorize no new services, speculative fallback, repeated purchases, higher spend or outreach. Reuse pilot/completed results. Persist request intents, accepted IDs and effective-input/config fingerprints with one supervisor lock and atomic export writer. Reconcile uncertain submissions. Preserve source IDs, duplicates, errors and pending rows. Export every 50 completions or 30 seconds without blocking admission. Finish with explicit unresolved counts and zero queued/running work.

### Waterfall execution

Use separate quota gates/queues for QuickEnrich, Datagma, Findymail and LeadMagic, respecting confirmed shared scopes. Bootstrap with 128 aggregate external slots, then size capacity from measured latency and available request limits; 128 is not a ceiling. Raise configurable local capacity when it is the measured bottleneck. Remove the mandatory 64 → 128 → 256 staircase and batch barriers.

Keep QuickEnrich → Datagma → Findymail → LeadMagic sequential per contact, stopping at the first usable email. In a Deepline Play place the full sequence inside one per-row async mapping callback, immediately advancing misses and completing found rows. Use supported stable execution IDs and enough aggregate row/external-call capacity to supply confirmed throughput. Terminal results are required; errors stay blocked. Avoid a CLI process per individual lookup.

When verification is separately authorized, pass ready found-email rows immediately to its queue. Deduplicate handoff and apply bounded backpressure when downstream is saturated. Never repurchase successful lookups because verification failed.

## Deliverable

Preserve input columns and add `email`, `email_source`, `email_verification_status`, `waterfall_status` (`found`, `not_found`, or `blocked`), and a concise provider attempt trail. For batches, export the full result CSV and provide its path and the actual Deepline Play/run link. Report actual charged credits and USD when available, distinguishing estimates or pending charges. Do not send emails or enroll contacts into campaigns as part of this skill.
