---
name: deepline-agent-light
description: Low-cost Deepline row enrichment and data manipulation using only Serper Google Search plus openai/gpt-5.4-mini. Use when a user wants to add, verify, classify, extract, normalize, or transform columns in a CSV, spreadsheet export, URL list, or other row-based dataset; wants a 20-row pilot before scaling; or wants measured cost per row and a reviewable output list.
---

# Deepline Agent Light

Use Deepline's direct SDK tools to manipulate row-based data quickly and cheaply while preserving evidence and avoiding unsupported guesses. Optimize for short wall-clock time as well as low cost.

## Intake

If the user has not already supplied both pieces, ask exactly:

> What data do you want to manipulate using this agent, and what output do you want?

Also obtain the input file, table, URLs, or rows. Do not ask questions already answered by the user.

## Fixed stack

Use only:

- `serper_google_search` for web evidence.
- `ai_inference` with model `openai/gpt-5.4-mini` for extraction, classification, verification, and structured output.
- Local deterministic code for CSV parsing, normalization, joins, state, and exports.

Do not use `deeplineagent`, Exa, Firecrawl, or another model/provider unless the user explicitly changes the stack.

Before execution, read the installed `deepline-gtm` skill and its `enriching-and-researching.md` instructions. Follow its authentication, direct-SDK, billing, approval, retry, persistence, and session-sharing requirements.

## Workflow

1. Create a descriptive project-local directory under `deepline/data/`. Never modify the source file in place.
2. Inspect the input shape without loading a large dataset into context. Preserve every source column and row identifier.
3. Define the requested output columns and a strict JSON Schema. Use `null` for unsupported results; never guess.
4. Search/describe the live `serper_google_search` and `ai_inference` contracts before calling them.
5. Build a resumable local SDK script with persisted row state, explicit retry/backoff, bounded parallelism, and successful-row skipping.
6. Run the required Deepline approval sequence. Use a one-row exact pilot first when required by the installed Deepline policy, show the real output and projected 20-row cap, and obtain approval before paid scale.
7. Run the first 20 source rows, or all rows if fewer than 20. Keep the pilot representative; do not cherry-pick easy rows.
8. For each row, use the smallest useful Serper result count. Feed only bounded titles, URLs, and snippets to GPT-5.4 Mini. Require evidence appropriate to the requested field.
9. Write results incrementally. Keep unresolved rows with blank requested fields and a reason rather than dropping them.
10. Validate row count, requested-column coverage, source preservation, domain/identity consistency when relevant, and malformed outputs.
11. Always generate and return a reviewable HTML list/table for the first 20 results, plus a CSV. The HTML preview is mandatory, not optional.

## Speed rules

- Start useful work immediately when the input and requested output are clear. Do not repeat answered questions.
- Deduplicate stable lookup keys such as normalized company domains, people, or URLs, then map results back to all source rows.
- Cache completed lookups and reuse them across duplicates and reruns.
- Run independent Serper searches concurrently.
- Process independent rows with bounded concurrency. Start at 4 concurrent rows; increase to 8 only when the provider remains healthy and no rate limits appear. Reduce concurrency on 429s or transient failures.
- Batch cheap GPT classification or query-planning steps when one structured call can cover multiple rows safely.
- Keep search result counts and prompt context bounded. Avoid redundant searches and repeated contract discovery within the same run.
- Validate once with a focused post-run audit instead of repeatedly rechecking successful rows.
- Send a concise progress update at least every 60 seconds during long runs.

## Cost report

Measure actual pilot spend from Deepline billing before and after the 20-row run. Report:

- Total credits and approximate dollars for 20 rows.
- Average credits and dollars per processed row.
- Cost per successful/verified row when applicable.
- Projected cost for the remaining dataset using the measured average.
- Coverage counts: successful, unresolved, skipped, and errored.

Always state the average dollar cost per processed row explicitly using this form:

`Dollar cost per row: $X.XXXX`

Compute it from the actual 20-row charge divided by the number of processed source rows. If fewer than 20 rows exist, divide by the actual processed count. Also state when deduplication or skipped rows reduced the average.

Do not present an estimate as an exact charge. Note when skipped rows made the average cheaper than rows requiring searches.

## Output rules

- Always return the first 20 results as a clickable HTML list/table so the user can inspect them before approving the remainder. Also return the corresponding CSV.
- Put the requested output columns directly in the HTML table; do not make the user open evidence JSON to review the result.
- Include `Dollar cost per row: $X.XXXX` in the same handoff as the HTML link.
- Preserve evidence URLs and a concise verification note when research is involved.
- Distinguish a data value found from a value independently verified.
- Never substitute a publisher, directory, investor, or similarly named entity for the target company/person.
- Stop after 20 rows unless the user explicitly approves further processing.
