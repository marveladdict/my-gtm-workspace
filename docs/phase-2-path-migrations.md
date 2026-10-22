# Phase 2 path migrations

All 32 moves preserve original bytes and were performed with `git mv`. Paths use one lowercase, kebab-case category and one skill slug. Empty abandoned directory containers were removed; no source files were deleted.

The machine-readable mapping is [catalog/path-migrations.json](../catalog/path-migrations.json). The baseline records original paths, stable IDs, sizes, hashes, and the exact starting Git commit.

| Original path | Canonical path | Reason |
| --- | --- | --- |
| `skills-library/Social content/SKILL.md` | `skills-library/content-ops/social-content/SKILL.md` | Social publishing belongs to content operations; normalize case and add skill slug |
| `skills-library/content-ops/content-ops/SKILL.md` | `skills-library/content-ops/expert-panel/SKILL.md` | Use the actual frontmatter skill name; original directory misidentified the evaluator |
| `skills-library/development/ad-creative/SKILL.md` | `skills-library/paid-distribution/ad-creative/SKILL.md` | Ad creation belongs to paid distribution rather than development |
| `skills-library/development/revops/SKILL.md` | `skills-library/operations/revops/SKILL.md` | Revenue operations belongs to operations rather than development |
| `skills-library/devops/mcp-builder/SKILL.md   Copy` | `skills-library/devops/mcp-builder/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/imports/michael-saruggia/icp/icp-onboarding/SKILL.md` | `skills-library/qualification/icp-onboarding/SKILL.md` | Flatten import provenance path; preserve source context in baseline/catalog |
| `skills-library/linkedin/the-linkedin-creator/SKILL.md   Copy` | `skills-library/linkedin/the-linkedin-creator/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/paid-ads/SKILL.md` | `skills-library/paid-distribution/paid-ads/SKILL.md` | Paid advertising belongs to paid distribution; add skill slug |
| `skills-library/sdr-tools/skills-library/hubspot-automation/SKILL.md` | `skills-library/sdr-tools/hubspot-automation/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/sdr-tools/skills-library/sdr-outbound-rules/SKILL.md` | `skills-library/sdr-tools/sdr-outbound-rules/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/sdr-tools/skills-library/sdr-tools/full-crm/SKILL.md` | `skills-library/sdr-tools/full-crm/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/sdr-tools/skills-library/sdr-tools/full-sequence/SKILL.md` | `skills-library/sdr-tools/full-sequence/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/security/static-analysis/SKILL.md   Copy` | `skills-library/security/static-analysis/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/autoresearch/SKILL.md` | `skills-library/conversion-optimization/autoresearch/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/conversion-ops/SKILL.md` | `skills-library/conversion-optimization/conversion-ops/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/form-cro/SKILL.md` | `skills-library/conversion-optimization/form-cro/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/page-cro/SKILL.md` | `skills-library/conversion-optimization/page-cro/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/popup-cro/SKILL.md` | `skills-library/conversion-optimization/popup-cro/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/conversion-optimization/signup-flow-cro/SKILL.md` | `skills-library/conversion-optimization/signup-flow-cro/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/buying-signals-6/SKILL.md` | `skills-library/gtm-strategy/buying-signals-6/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/claude-persona/SKILL.md` | `skills-library/gtm-strategy/claude-persona/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/competitor-finder/SKILL.md` | `skills-library/gtm-strategy/competitor-finder/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/gtm-action-thinker/SKILL.md` | `skills-library/gtm-strategy/gtm-action-thinker/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/gtm-philosophy/SKILL.md` | `skills-library/gtm-strategy/gtm-philosophy/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/gtm-plays-11/SKILL.md` | `skills-library/gtm-strategy/gtm-plays-11/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/icp-definer/SKILL.md` | `skills-library/gtm-strategy/icp-definer/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/market-research-edp/SKILL.md` | `skills-library/gtm-strategy/market-research-edp/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/offer-definer/SKILL.md` | `skills-library/gtm-strategy/offer-definer/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/outreach-4-categories/SKILL.md` | `skills-library/gtm-strategy/outreach-4-categories/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/persona-definer/SKILL.md` | `skills-library/gtm-strategy/persona-definer/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/skills-library/gtm-strategy/value-prop-lister/SKILL.md` | `skills-library/gtm-strategy/value-prop-lister/SKILL.md` | Normalize duplicated directory prefixes and/or malformed filename |
| `skills-library/sales-prospecting/competitor-engagers/SKILL.md` | `skills-library/social-prospecting/competitor-engagers/SKILL.md` | Engagement-based lead sourcing belongs to social prospecting |

No structural exceptions remain for skill paths. Non-skill library README/source notes intentionally remain outside skill directories. Existing references inside imported instructions were not rewritten; unresolved paths are recorded in each catalog entry. Our documentation and generated index use the canonical paths.
