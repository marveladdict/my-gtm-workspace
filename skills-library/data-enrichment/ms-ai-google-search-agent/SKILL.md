---
name: ms-ai-google-search-agent
description: Research company domains through indexed web results and extract sourced row enrichments with GPT-5.4 mini. Use for search-based list enrichment and store product-category personalization, especially when direct website access is blocked.
---

# MS_AI_Google_Search_Agent

Research company domains using search evidence, then extract the requested answer with **GPT-5.4 mini**. The default search provider is **OpenAI web search**, not Google specifically. Explain that distinction when relevant; do not claim to have searched Google without actually using it. Direct website scraping is optional, not the default dependency.

## Inputs and scope

Use the current list and instructions when already supplied. Otherwise obtain the input file/domain column, research question, exact output shape and one example. Preserve any user-specified model, provider, language and budget.

This skill is reusable row research. Apply the store-personalization preset below only for requests about what stores sell. Creating a skill or approving a pilot does not authorize enrichment of unrelated lists.

## Search and extraction

1. Reuse relevant saved search evidence and completed results before purchasing another search. Cache by normalized domain, research question, search configuration and evidence date. Reuse extraction only for identical evidence, prompt, model, schema and settings. Preserve all original source rows and duplicates in the output.
2. With no adequate evidence, search the exact domain plus terms appropriate to the question. For product categories, start with domain + shop/prodotti/catalogo. Prefer indexed official product and category pages. If unclear, check official brand social pages or retailer descriptions that clearly match the company/domain. A search hit from a namesake is not evidence for the input company.
3. Default to **one paid search-tool call per unique domain** in the pilot. The tested implementation uses `gpt-5.4-nano` to collect a compact research summary and supporting URLs, then `gpt-5.4-mini` to extract the final answer. Do not use nano's initial category as the final answer merely because its formatting passes. No-tool mini extraction from saved evidence incurs no new search fee. Read [references/api-workflow.md](references/api-workflow.md) for implementation, credentials and cost accounting.
4. Keep evidence and citations separate from the requested answer cell. Save search actions, returned source URLs, research summary, retrieval time, model outputs and API usage. A generated research summary is not a verbatim quote or independently verified website extract. Prefer direct returned snippets when available, and preserve uncertainty when only summaries are available.
5. Make one compact extraction call per effective input using mini, `reasoning.effort: none`, `store: false`, structured output and a small appropriate output limit. Validate format locally **and** check that the answer addresses the question and is supported by the saved evidence. A valid schema or real URL alone does not establish correctness.
6. For an invalid or unsupported extraction, allow **one targeted mini correction using the same cached evidence**. Explain the actual failure; do not blindly repeat the call. If still wrong, leave blank and record why. Do not manually invent a replacement or quietly reuse another company's answer. An existing supported model output can be retained, with its model/source and selection reason recorded.
7. If evidence itself is missing, a stronger model cannot repair it. Mark that separately from extraction failure. Another search can be useful, but only within the user's authorized search allowance and budget; otherwise include it in the proposed next step. Do not switch to paid proxies, scraping services or another search provider without authorization.

## Store-personalization preset

For a request like the workflow that created this skill:

> Ho notato il vostro store di {{personalization}}, ma il vostro brand non appare su ChatGPT quando cerco la categoria.

Return one natural **Italian** product-category noun phrase, **lowercase**, **maximum three words**, **no commas**, no leading `di`, no sentences and no lists of unrelated products. Prefer the most specific representative category supported by the main catalog. A natural established category such as `frutta e verdura` is allowed; do not reject every conjunction mechanically.

Examples of the output shape: `borse in pelle`, `abbigliamento ciclistico`, `carte da parati`. These examples are not facts to copy into other companies.

Reject brand names, audiences such as `donne`, activities such as `ciclismo`, malformed words fused to meet the word limit, and an incidental product presented as the whole catalog. Use a supported umbrella when several product types are sold. Determine whether there is an actual relevant shop; do not describe a school, bank or consultancy as a store solely because the domain was in the source list. An association may have a real shop, so inspect the evidence rather than rejecting by organization type alone.

A blank must distinguish missing evidence, uncertain identity, non-store, format failure and unsupported category. Never present unresolved text as a usable personalization.

## Pilot and scale-up

Process the **first 20 rows in original order**, or all if fewer. For an explicitly requested unresolved/blocked cohort, filter by that saved status first, then take its first 20 rows. Do not choose easier domains. Deduplicate identical work without removing duplicate source rows.

Before buying search calls, explain their additional fee and obtain authorization if it is not already present in the conversation. Use existing explicit authorization without asking again.

Deliver a readable preview of all pilot rows, including blanks, plus a CSV containing stable row IDs, original identifying fields, the requested output, status and source URL. Keep raw receipts and evidence in a separate audit. Save to the user's requested destination and verify the saved file exists and matches the output. Do not overwrite the user's main list with a pilot unless requested.

Report:

- Processed rows, usable rows, distinct domains and unresolved reasons.
- Initial research/extraction token costs, correction token costs, paid search calls and search fees separately; include failed billed attempts when known.
- **Dollar cost per processed row: $X.XXXXXXXX**, dividing unrounded total cost by every attempted source row, including duplicates and blanks. Also report cost per usable result.
- Estimated cost for the remaining cohort and full run, factoring in duplicate domains and evidence already cached. Label projections and uncertainty explicitly.

Use actual API token usage and current official prices. Calculated usage × prices is not a reconciled bill. Do not describe manual review, hardware or internet as included in API cost. Missing metering means incomplete cost, not zero. Report search plus model costs together when asked for cost per row; extraction-only cost must be labeled.

The historical combined search/nano-research/mini-extraction pilot cost approximately **$0.00995 per source row**. This is a reference example, not a guaranteed rate or a target to achieve by hiding costs. Cached-evidence mini extraction was much cheaper; website blocks, duplicates, prompt size, retries and search allowances change the rate.

After the pilot, ask to process the remaining rows with the stated model, search allowance and estimated additional cost, **unless explicit authorization already covers that full run**. A substantially changed prompt/provider/spend requires a new bounded pilot and approval to expand. Do not rerun completed pilot purchases when continuing. Pause before costs materially exceed the approved estimate or a new paid service is needed.

## Durable execution

Use persistent API connections and bounded concurrent retrieval/inference/validation queues. Bootstrap inference with four authorized calls; learn request/token limits from live response headers before adapting concurrency. Numeric API limits must be confirmed, not inferred from public tier tables. Honor host throttles and Retry-After; avoid hidden retries.

Persist effective-input/config fingerprints, request intents before submission, response IDs/usage immediately on receipt, and row results. Reconcile uncertain submissions rather than blindly repurchasing. Use one supervisor lock and atomic exports, checkpointing about every 50 completions or 30 seconds. Keep credentials out of saved artifacts. Finish with explicit blank/failure counts and zero queued/running work.
