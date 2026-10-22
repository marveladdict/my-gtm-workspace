# FULL CSV

Use when the user uploads a CSV file containing contacts (LinkedIn URLs, names + companies, or any combination) and wants to enrich them with verified emails and phone numbers via FullEnrich. Parses the CSV, validates structure, runs bulk enrichment with user confirmation, and presents enriched results as a table in chat with a download option. Triggers on: "enrich this CSV", "enrich my file", "upload contacts", "bulk enrich", or any request involving a CSV/spreadsheet of contacts to enrich.

## Creator

FullEnrich

## Source

ColdIQ

## Platform

Claude / Codex

## Category

List Building

## Install

```bash
claude mcp add --transport http fullenrich https://mcp.fullenrich.com/mcp
```

## Original Source

https://coldiq.com/skills/full-csv
