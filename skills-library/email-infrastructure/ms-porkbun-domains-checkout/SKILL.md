---
name: ms-porkbun-domains-checkout
description: Find and price available Porkbun domains using its official MCP, search .com first, and request confirmation before purchasing. Guide PayPal checkout in the embedded browser. Use for domain sourcing, checkout preparation, and approved domain purchases.
---

# MS_Porkbun_Domains_Checkout

Find the requested quantity of relevant domains, verify live prices through Porkbun MCP, and present a concrete purchase proposal. Buy only after explicit confirmation of the selected names and total.

## Intake and keyword expansion

Ask for the domain count, related keywords, and first-year budget only when missing. Bundle missing questions and do not repeat information already supplied. Suggest growth, marketing, GTM, experiment, and advertising as default themes without restricting names to an existing brand.

For every chosen keyword, generate exactly five synonyms or close semantic alternatives. For acronyms, use expanded phrases or related concepts. Include the original keywords and all five alternatives in the candidate pool; briefly show the expansion.

Default to approximately US$3 per domain for the first year, allowing up to $3.10 unless the user specifies another budget or hard cap. Never silently increase the budget.

## MCP first

Use the official connected Porkbun MCP at https://mcp.porkbun.com/mcp for pricing, availability, domain metadata, and approved registrations. Discover the available tool schemas before constructing calls.

- Use `get_pricing` with explicit TLDs, beginning with `com`.
- Use `check_domains` in batches of at most 25 names rather than single-name loops. Deduplicate candidates. Inspect `domains`, `invalid`, and `unresolved`; unresolved names are neither available nor taken. Retry unresolved names once, then disclose uncertainty. Respect returned rate limits.
- Read first-year registration price, renewal price, premium status, and minimum term from the domain-specific response. AI suggestions and standard TLD pricing alone do not prove availability.
- Use `get_domain` to recognize names already owned and to verify purchases and auto-renewal afterward. Do not buy or renew an already-owned name as a substitute for a new registration.
- If MCP is missing or unauthenticated, use its supported connection/sign-in flow. Do not extract OAuth credentials from Keychain, request secrets in chat, or create repeated credential prompts. Report any actual connection blocker.

Use MCP for research and verification; use the visible Codex embedded browser for shopping-cart preparation and PayPal checkout. PayPal is the user’s established default payment preference unless they choose another method. Explain once that MCP does not expose PayPal payment and continue in the embedded browser; this is a normal checkout route, not a blocker. Porkbun AI search can suggest names, but verify them through MCP.

## Search .com first

Always evaluate .com first, even when the budget is below its standard price. Check current .com pricing and applicable Porkbun promotions; verify coupon eligibility, quantity limits, extra fees, and minimum purchase terms before counting a discount toward the requested quantity.

If .com exceeds the budget, state its verified price and total for the requested count. Do not keep testing different standard .com names hoping for a lower extension price. Ask whether to raise the budget for .com or consider .pro/.co. Do not silently substitute extensions. Other extensions or registrars require the user's request or approval.

After the user chooses an affordable extension, generate readable relevant names without unnecessary numbers or hyphens, combining keywords naturally with short modifiers. Exclude out-of-budget premium and aftermarket names. Choose exactly the requested count with a useful spread across the supplied themes. Stop once enough eligible names are verified. If two successive candidate batches add no eligible names, report the shortfall and ask whether to broaden the criteria.

## Prepare the purchase proposal

Default to one-year registrations without paid hosting, mailboxes, or other add-ons. Preserve unrelated existing cart items and avoid duplicates if using the website. Bulk auto-add is allowed only for a list limited to the verified selection.

Before requesting purchase confirmation, finish the concrete review:
- List every selected domain, its first-year price and renewal price, and the total in USD, including known mandatory fees or taxes.
- State the one-year term, payment method or funding source, and auto-renewal choice. Apply the user's established preference: auto-renewal off for purchased domains unless they request otherwise. Do not change account-wide defaults without authorization.
- For MCP registration, use a dry run when useful to check funds, verification requirements, and eligibility without charging. Convert quoted USD to integer `cost_cents` exactly; never confuse cents with dollars.
- For website checkout, verify the cart count, names, prices, terms, and total. A cart does not reserve domains.

Ask explicitly whether to buy that exact selection for the stated total. Finding domains, invoking the skill, preparing a cart, or saying "continue" during research is not purchase approval. A clear approval of the concrete proposal authorizes the approved purchase; do not ask the same question again unless names, amount, funding source, or material terms change. Obtain any action-time confirmation required by the active browser or payment tools.

## Buy after confirmation

After approval, recheck availability and price. Stop and request a revised approval for any changed selection or increased total; never substitute names automatically.

Use only the approved funding source. For PayPal, follow the embedded-browser checkout below. Use MCP `register_domain` with the exact quote in `cost_cents` only when the user chooses an MCP-supported payment method. Do not treat a zero account-credit balance as a PayPal blocker or tell the user to buy credit when paying directly through PayPal. Do not top up credit, enable automatic top-ups, switch payment providers, or fund a wallet without explicit authorization.

### Guided PayPal checkout in the embedded browser

Keep the embedded browser visible and guide the user through the actual checkout, carrying forward the approved names, amount, and payment method.

1. Reuse the relevant Porkbun tab and signed-in session. Prepare the cart through the website’s bulk search with only the verified selection; inspect the existing cart first and preserve unrelated items. Verify every domain, one-year term, no paid add-ons, and the approved total before continuing to billing.
2. Select PayPal by its current labeled control and verify the selected state. If checkout requires accepting legally binding agreements, request the action-time confirmation required by the browser tool, explaining any automatic-renewal language and the plan to verify auto-renewal off individually afterward. Existing purchase approval remains valid; do not ask for purchase approval again unnecessarily.
3. Continue to PayPal and inspect the current page. Perform authorized routine sign-in when possible; hand over only for a required login, verification code, payment approval, or other step that cannot be completed under the active tool policy. State the exact next action and leave the tab open. Never ask for passwords in chat. Inspect the amount and funding source; do not approve a charge or authorization above the user’s limit without revised approval.
4. After the PayPal return, wait for Porkbun’s order result and read the paid invoice. A redirect or processing indicator alone is not proof of payment. Verify the invoice’s amount, PayPal payment method, all selected names, terms, and item statuses. Do not restart checkout while the outcome is uncertain.
5. Verify every domain through MCP `get_domain` and disable auto-renewal only where still enabled, then read the metadata again. Report paid orders and pending registry activation separately.

If an MCP dry run still reports unverified contact details after the user has verified them, check the signed-in website’s current verification state before asking for another code. Do not repeatedly send codes or let a stale MCP verification result prevent preparing the PayPal cart.

If browser controls do not respond, inspect the current UI and documented loading/errors, then try a fresh tab in the same embedded browser once before declaring a blocker. Recheck the cart after recovery to avoid duplicates. Do not stop at an unresponsive click or direct the user to complete the entire purchase elsewhere when the embedded-browser flow can still be recovered. If genuinely blocked, report the concrete failure and preserve the checkout tab with a precise user step.

Inspect each purchase response before retrying. For an uncertain result, check domain/order status first to avoid a duplicate purchase. Preserve an idempotency identifier when the interface supplies one. Stop on an unexplained charge or partial failure and report which names succeeded; do not restart the whole order.

Verify each purchased domain with `get_domain`. When auto-renewal should be off, call `update_auto_renew` with `status: "off"` only for domains still enabled, then read the metadata again. A disabled account default is not proof of the individual settings. Report pending registry processing accurately and distinguish it from completed registration. If the user completes payment themselves, resume verification once payment completion is confirmed.

## Final response

For a proposal, return the names, first-year and renewal prices, total, and a concise purchase-confirmation question. Include a checkout link when a cart was prepared, preserving its browser tab and noting session-specific limitations when relevant.

After purchase, report the confirmed result, amount charged, any pending or failed registrations, and the individually verified auto-renewal status. Do not claim payment or registration succeeded from a cart or redirect alone. If no purchase was made, say so.
