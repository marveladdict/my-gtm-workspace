---
name: ms-hypertide-swap-domains
description: Replace a supplied list of Hypertide domains with unused domains already owned on Porkbun, preserving Google or Outlook providers and the existing Hypertide tier, at zero replacement cost, with random American mailbox usernames and sender names.
---

# MS_Hypertide_Swap_Domains

Input: the user's list of domains to replace. Find those domains in their Hypertide account and replace them with unused domains already owned in their Porkbun account. Do not independently select domains based on performance unless requested.

## Required outcome

- Outlook/Microsoft/Entra stays Outlook; Google stays Google. Determine each original's actual provider; do not infer it from its name or convert providers to achieve a ratio.
- Use already-owned Porkbun domains. Replacement charges must be $0, with no purchases, paid new orders, upgrades, added subscriptions, or higher monthly spend. Preserve the existing Hypertide tier and mailbox allocation.
- Assign randomly selected common American first and last names to mailbox usernames and sender display names. Avoid the account owner’s name and username variants. Use distinct plausible combinations, not the identities of known people. Apply to every mailbox on the new domains; do not rename unrelated existing domains or the account owner/login.
- Preserve original tags and warmup settings and existing sending-tool connection. Provisioning completion and warmup readiness are separate states.

## Discover and prepare

Use purpose-built MCP/API tools where available, with the authenticated Hypertide UI as fallback. Discover current API documentation rather than guessing endpoints. A standalone API key may allow order reads without authorizing the app's replacement routes. Never treat a paid new-order API as equivalent to free replacement. Do not extract browser session credentials or hardcode secrets into the skill, files, or logs.

Resolve every input domain in Hypertide; record provider, status, mailbox count, tier and current monthly spend. Missing or ambiguous originals remain unresolved rather than being silently replaced with different targets.

Use Porkbun inventory and DNS, hosting, mailboxes, and forwarding evidence to find enough active, unused domains. Default parking records alone can indicate unused; a pending free mailbox trial with no address is not an active mailbox. Exclude domains already assigned in Hypertide or the connected sending tool, and any domain showing active hosting, email, forwarding, or other use. Keep one unique replacement per original. Do not purchase domains if inventory is insufficient.

Record the exact original-to-new mapping, original provider, names to assign, and zero-cost/tier checks in a local checkpoint before submission. Routine selection within these constraints is authorized by invocation; do not require another approval unless a material change or applicable tool policy requires it.

## Execute replacement

In the authenticated Hypertide replacement flow, select **I have my own domains**, which must show **$0.00 (no cost)**. Use **Copy tags and warmup settings**. If username editing is available during replacement, configure the American names then. Otherwise record that names still need changing; inherited account-owner usernames are not an acceptable finished outcome.

Prepare the assigned nameservers for each replacement. Update only those domains through Porkbun's nameserver tool and verify the registrar values match Hypertide. Registrar selection is Porkbun and DNS setup is manual nameservers when using this path. Do not change unrelated DNS or invent a reply-relay destination. Backup-pool placement is optional only when requested or needed to preserve a documented existing setting.

Validate and confirm the free replacements. Reconcile results individually: originals cancelled and new domains processing means replacement accepted, not fully live. Partial bulk success requires retrying only failed mappings, never resubmitting successful ones. Retry a failed mapping once after checking the visible error and prerequisites; if it fails again, retain the original live domain and report the blocker. Do not work around failure by purchasing or upgrading.

Use **Verify NS** for accepted new domains and record DNS activation results. Confirm provider, mailbox allocation, unchanged tier, and monthly spend against the baseline.

## Mailbox names and completion

Inspect the new domains' mailbox configuration. A shared order's **User Configuration** may still show the inherited name; it is not proof that every new mailbox has been renamed. Use domain-scoped **Users** editing or a documented equivalent to set both local parts and display names, then verify all new mailboxes and their sending-tool identities. Avoid editing a shared configuration if that would change unrelated domains.

Hypertide can disable **Users** and credentials while domains are **Processing**. Do not bypass disabled controls or claim the names are changed. Save the desired names and exact remaining work in the checkpoint, explain that provisioning blocks editing, and resume when the user requests a follow-up. Do not create a background monitor or send support messages without authorization. Expected setup time shown by the replacement UI has been about 24 hours; recheck current UI wording before quoting an estimate.

Output a concise per-domain report with original, replacement, provider, replacement status, username/display-name status, and any unresolved error. State replacement cost, tier/monthly-spend result, and DNS verification. Distinguish accepted, processing, live, and renamed. Include screenshot proof when using browser mutation tools. The workflow is complete only after replacement and the requested mailbox-name changes are verified, or report a concrete remaining blocker without claiming full success.
