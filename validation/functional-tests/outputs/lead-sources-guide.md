# Source-mix recommendations — fictional planning test

| Brief | Primary / backup from source matrix | Proposed modular flow |
| --- | --- | --- |
| A: 120 precise US SaaS Support Directors | Sales Navigator / Apollo filtered by role | Role/segment selection → reviewed export → enrichment only for missing fields → independent email verification → deduplicate → import-ready table |
| B: account lookalikes of two fictional pilots | Ocean.io / data-workspace account search | Supplied pilot attributes → similar-account candidates → confirm size/function fit → select roles → verify before any later outreach |
| C: niche local dental clinics | Local directories / Openmart | Metro/vertical criteria → source candidates → verify operating location and independence → enrich only needed business fields → deduplicate |

The source lists Sales Navigator for quality/precision, Ocean.io for lookalikes, Openmart for local/SMB and directories for niche verticals. Apollo provides a volume-oriented backup for A, with verification rather than assumed data quality. For C, combining a directory with a local/SMB source can reveal coverage gaps; do not treat duplicate listings as additional clinics.

## Modular QA gates

1. Define exact inclusion fields before retrieving anything: role/seniority for A; similarity criteria for B; metro and independent-clinic status for C.
2. Preserve source identifier, observation date and inclusion reason; deduplicate account/domain/location before person-level work.
3. Separate source selection from enrichment and email verification. An available record is not a verified contact or permission to send.
4. Output only approved fields into a later import template; hold unknown verification states.

The inline LeadMagic/Apollo/Bouncebean and Prospeo/Sales Navigator paths are proposed patterns, not installed code or bundled files. Vendor current coverage, prices, rights and connector behavior were not verified. ColdIQ is also mentioned by the source, but no subscription or connection is needed for this planning deliverable. No leads were retrieved, scrapers run or accounts connected.
