---
name: ms-verify-email
description: Verify existing email lists with MillionVerifier, identify mail providers and security gateways through DNS, and use LeadMagic only for risky results. Run a 20-email pilot with dollar costs and a full-run estimate before requesting approval.
---

# MS_Verify_Email

Use this ordered workflow for an existing email column: **MillionVerifier → DNS MX lookup → LeadMagic for risky emails only**. This skill verifies supplied addresses; it does not find new ones or send outreach.

## Input and authorization

Infer the current file and email column from the conversation. Use the first 20 nonblank email rows in original order (or all if fewer), preserving original row IDs and duplicates. Report how blank inputs are treated. Do not select only easy addresses. Deduplicate provider requests by normalized address and DNS queries by domain, then map results to every original row.

Use MillionVerifier credentials from a secure environment variable or hidden prompt. Never put a key in the skill, scripts, logs, saved request URLs, or output. Reuse already authorized credentials without asking again. Obtain the user's USD purchase price per MillionVerifier credit when possible; do not confuse credit balance with dollar cost. Use a verified public price only as a labeled assumption when the purchase price is unavailable. Do not hardcode a particular account's rate into this skill.

The requested pilot is authorized. Stop after its complete results, costs, and estimate and ask before processing additional rows. Existing explicit full-run authorization in the same workflow need not be requested twice.

## 1. MillionVerifier

Use the official [Single API](https://developer.millionverifier.com/), `GET https://api.millionverifier.com/api/v3/`, with `api`, `email`, and a bounded `timeout` (20 seconds is a reasonable default). Use no outbound email sending.

The helper `scripts/mv_dns.py --input <csv> --email-column <column> --out <run-dir> --limit 20` performs this stage and stage 2, saving raw responses and checkpoints. It needs Python `requests` and `dig`. API keys stay in memory; the helper does not log request URLs. Inspect cached results before reuse; require matching email, live response, freshness appropriate to the task, and valid provenance. Reuse the same-session pilot when scaling instead of paying again. The helper's `--approved-full` flag is an execution guard, not user approval.

Retain all returned fields: `quality`, `result`, `resultcode`, `subresult`, `free`, `role`, `didyoumean`, `credits`, `executiontime`, `error`, `livemode`, plus timestamp and raw response. `free` means a free email provider, **not a free verification**. `credits` is account balance, not per-request charge. Retain inconsistent/unknown fields rather than inventing values.

Stop on authentication, credit exhaustion, or recurring transport errors. Preserve successful results; do not blindly repeat uncertain paid requests. If a timeout has no usage/billing evidence, report that cost as unknown and retry only within the user's scope and budget.

## 2. DNS provider and gateway

Query public MX records once per unique email domain with bounded concurrency/timeouts. Keep priorities, hostnames, query time and DNS status. Cache within the run. Direct `dig` lookups have no added per-query API fee under ordinary local DNS use; hardware, internet and electricity are excluded from that statement. Paid DNS services require a separate disclosed cost.

Keep separate columns for `dns_mail_provider` and `dns_security_gateway`. Match exact hostnames or domain suffix boundaries, never arbitrary substrings. The helper recognizes Google Workspace/Gmail, Microsoft 365, Namecheap Private Email, Neo, Barracuda, Mimecast and Proofpoint; unknown patterns must remain unknown unless checked against official documentation.

MX records show the public receiving route. A visible gateway can hide the mailbox host. “Not detected in MX” does not mean absent: API-integrated or internal gateways may be invisible. No-MX, null-MX, NXDOMAIN and lookup failure are distinct statuses. Do not infer a mailbox provider from a domain registrar, a website host, or SPF authorization alone. Keep LeadMagic's provider assertions separate from DNS observations.

Useful official mappings: [Neo](https://support.neo.space/hc/en-us/articles/13907270886681-How-can-I-verify-my-domain), [Google](https://support.google.com/a/answer/9222085), [Microsoft](https://learn.microsoft.com/en-us/exchange/mail-flow-best-practices/manage-mailboxes-using-microsoft-365-or-office-365), [Namecheap](https://www.namecheap.com/support/knowledgebase/article.aspx/1262/2176/what-does-namecheap-private-email-dns-verification-imply/), [Barracuda](https://documentation.campus.barracuda.com/wiki/spaces/EGD/pages/2850986), [Mimecast](https://mimecastsupport.zendesk.com/hc/en-us/articles/34000417366675-Account-Settings-Mimecast-Gateway-Configuration).

## 3. LeadMagic fallback

Only call LeadMagic when MillionVerifier returns `quality=risky` or `result=catch_all/unknown`. A role-based address is not by itself risky. Do not send Good/Ok or Bad/Invalid/Disposable results to the fallback. Provider errors are not risky classifications.

Use the available Deepline CLI: check connection with `deepline preflight --json`, inspect `deepline tools describe leadmagic_email_validation`, then execute with only the known email. Do not invent person names. Read the current price from the catalog. For large approved runs, use Deepline's supported batch/Play execution and checkpoints; inspect the current contract before implementation. Save request/job identifiers, raw result, and billing. Do not repeat a paid call just to retrieve its result.

Retain `email_status`, role flag, provider, MX record, gateway, gateway type, security-gateway flag, company fields, validation timestamp/codes, and all other returned fields. Export nested company data in a detailed JSON audit and useful CSV columns. Record DNS/LeadMagic discrepancies rather than silently overwriting.

For final status, preserve MillionVerifier's verdict and label a successful fallback explicitly (e.g. `valid_by_leadmagic`, with the original `catch_all`). Other fallback verdicts remain explicit. Never turn an error, unknown, or unresolved catch-all into valid. Validity is a provider assessment, not a delivery guarantee.


## Execution speed and durable progress

Target **100% of the confirmed available API request/token limit**. Use [references/limit-execution.md](references/limit-execution.md) and the tested scripts/limit_runtime.py scheduler for local workers. Replace fixed low concurrency with latency-sized capacity, separate replenished stage queues, persistent HTTP connections and live remaining/reset budgets. Keep batch barriers, human polling, billing reconciliation and full-file exports out of admission.

Resolve effective account/project/transport limits before labeling numeric settings confirmed. Share quota gates across all batches and operations in scope. Public provider limits and Deepline queue hints do not establish managed-account capacity. Unknown limits remain unconfirmed; tune bounded concurrency without inventing entitlements or measured speedups. Save limits.json and stage request/token utilization, concurrency, latency, throttles, cache reuse and backlog. Expose local resource ceilings when restrictive.

Preserve provider order/model, evidence checks, schemas, cost targets, required first-20 preview and existing authorization rules. Speed changes authorize no new services, speculative fallback, repeated purchases, higher spend or outreach. Reuse pilot/completed results. Persist request intents, accepted IDs and effective-input/config fingerprints with one supervisor lock and atomic export writer. Reconcile uncertain submissions. Preserve source IDs, duplicates, errors and pending rows. Export every 50 completions or 30 seconds without blocking admission. Finish with explicit unresolved counts and zero queued/running work.

### Verification execution

Use separate MillionVerifier, DNS and risky-only LeadMagic queues. The updated scripts/mv_dns.py implements persistent connections, account worker locking, exact request pacing, latency-sized concurrency, rolling admission and immediate ready.jsonl events with verification timestamps. Bootstrap MV at 64 slots and DNS at 32; expand MV to required in-flight capacity within configurable local resources. These settings are not API limits.

Supply --mv-rps <confirmed-account-rate> --limit-source <provenance> to target full confirmed direct-account RPS. --mv-max-workers is a local ceiling (default 512), not a provider cap; raise it or use async transport when needed. No guessed numeric account rate is baked in. Use only the request rate confirmed for the current account, with recorded limit provenance. Keep --approved-full --limit N for authorized full lists; flags are not approval.

A complete run needs a concurrent LeadMagic consumer and final join/export writer. Use runtime stage queues or supported durable Deepline execution. Match aggregate in-flight capacity to confirmed account/transport limits; avoid serialized 1–16-row jobs. Stream substantial ready chunks or row events while MV runs. Persist accepted IDs and immutable chunk membership, bind receipts to normalized email plus MV timestamp, and reconcile billing independently. Replays reuse accepted jobs/results.

Schedule DNS after every MV attempt, including isolated failures. Advance only successful risky/catch-all/unknown verdicts to LeadMagic. Errors and role flags alone do not qualify. Export valid-only using exact MV ok or LeadMagic valid verdicts; keep valid_catch_all, unknown, invalid and blocked separate. Reuse matching fresh evidence.

## Cost and delivery

Read current [MillionVerifier result/billing rules](https://help.millionverifier.com/email-verification/email-verification-results). Their current policy bills Ok, Invalid and Disposable; favorable credits for Catch-All/Unknown depend on account eligibility and the current goodwill programme. Do not guarantee that risky results are free. Separate billable units inferred from that policy from observed settled credit usage. Capture account balance before/after if available, but do not attribute unrelated account activity or stale balance fields to this run.

For LeadMagic, confirm posted usage using the current supported `deepline billing usage --help` options and match request IDs. Queued charges are provisional. Convert credits with the live account rate, not a memorized exchange rate.

Calculate with full precision:

- MillionVerifier USD = billable credits × user's USD per credit (or explicitly labeled assumed rate).
- Total = MillionVerifier + LeadMagic + any separately authorized service charges; include retries and prior pilot costs, but never charge reused results twice.
- Average dollar cost per processed row = total / all pilot input rows, including failures; also show cost per resolved result when some remain unresolved.
- Remaining estimate = pilot average × remaining row count; full estimate = pilot total + remaining estimate. Explain uncertainty from a 20-row sample, fallback frequency, deduplication and unresolved usage. Avoid claiming exact spend if any component lacks settled billing evidence.

Deliver a readable 20-row preview (email, MillionVerifier verdict, DNS provider/gateway, LeadMagic verdict, final status), a full CSV preserving input identifiers, and a detailed audit containing raw provider/DNS data and per-row costs. Show role/free flags and company enrichment when returned, at least in the full export. Save on Desktop when requested or established in the conversation.

Report outcome counts, stage-level costs, average dollar cost per row, observed fallback rate, remaining/full dollar estimates, reused-vs-new requests, and whether the amounts are measured, policy-calculated, or estimated. Unless existing explicit full-run authorization already covers this input, workflow and spend, stop and ask:

“Do you want me to run this workflow on the remaining [N] emails? Estimated additional cost: $[X].”

After approval, reuse the pilot, preserve mapping and failures, checkpoint progress, and monitor cost. Pause for a decision if the forecast materially exceeds the approved estimate or a new paid service is needed.
