# Phase 2 audit report

Audit date: 2026-10-22. Base: `ffbb214ebb3ec8e53f10ac8a00bc365730e54657` from current `origin/main`. Working branch: `phase-2-audit-catalog`. This report describes a local static audit, not a runtime, source-authenticity, or legal certification.

## Executive result

Inventoried all 158 collected files and read their complete contents with the standard-library analyzer. Reviewed their structure, extracted attribution, dependencies, instructions/quality signals, tool/environment assumptions, external-write and telemetry mentions, and functional relationships. Content-level findings include line evidence in each record. This automated static review is not a substitute for a full human approval review of each skill.

Repaired 32 file paths with Git moves and preserved all 906,164 original bytes. Built a generated catalog, searchable index, source registry, preservation baseline, functional comparisons, human-review notes, maintenance instructions, and regression checks. At the original audit handoff, nothing was installed, activated, pushed, merged, or published. A subsequent user request authorizes verification, a branch commit/push, and a pull request; those delivery results are reported separately. It does not authorize merging or activation.

## Before and after

| Measure | Before | After |
| --- | --- | --- |
| Exactly named SKILL.md files | 155 | 158 |
| Malformed SKILL.md Copy variants | 3 | 0 |
| Total collected skill/reference files | 158 | 158 |
| Top-level skill-bearing path buckets | 40, including malformed/import buckets | 38 canonical categories |
| Master catalog entries | 0 | 158 |
| Active imported skills | 0 | 0 |

The before-category figure is a literal filesystem bucket count, not a clean functional taxonomy. Nested duplicated roots and the import bucket made it misleading. All 38 current category names are lowercase kebab-case. Non-skill library README/provenance documents remain separate; they are not counted as skills.

All skill files now use `skills-library/<category>/<skill-slug>/SKILL.md`. [The migration map](phase-2-path-migrations.md) lists every old/new path and reason. Besides the reported problems, `ad-creative` moved from development to paid distribution, `revops` moved to operations, `icp-onboarding` moved from the import nesting to qualification, and the misnamed content-ops evaluator directory became `expert-panel`. The unexpected Social content file is a ColdIQ-labeled Corey Haines install pointer, now `content-ops/social-content`; its creator and install target remain unverified claims.

Imported instructions were not rewritten. Broken/outdated paths in their bodies are preserved and documented. Generated documentation uses current paths; abandoned empty path containers were removed. Original top-level path counts and per-file identity/hash records are in [the baseline](../catalog/phase-2-baseline.json).

## Quality and package completeness

| Documentation class | Count | Meaning |
| --- | --- | --- |
| complete_reference | 21 | Input, workflow, output, and validation signals found with no detected required companion-path gap |
| external_reference_only | 48 | Description/metadata and install pointer; actual implementation not bundled |
| missing_dependencies | 53 | Absent companions or unresolved relevant external resource paths |
| requires_review | 36 | Other instruction documents needing interpretation/completeness review |

There are 110 instruction documents and 48 pointers. The package pass identifies 57 standalone-document candidates, not certified complete standalone packages. Of these, only the 21 complete_reference records meet the documented static quality rules; the rest still need interpretation. **Zero packages have been runtime-verified or approved for activation.** Detected signals can include examples or quoted instructions; absence of a signal is not proof of a missing capability.

## Missing resources and dependencies

- 47 files have 147 distinct per-file references classified as absent companions. These are static findings requiring context review, not an assertion that every mention must execute.
- 36 files mention external/home/placeholder paths. These can include generated outputs; they are unresolved rather than checked on another machine.
- 137 files mention external services. Mention does not establish mandatory use, available authentication, current pricing, or an active connection.
- Catalog `dependencies.local_references` separates missing companions, conditional/optional absences, unresolved external paths, and input/output/examples. `subskill_references` resolves collected skill commands when possible; unresolved slash references may also be API routes and need interpretation.

Representative gaps: Smartlead reply scoring/upload/inbox tools reference absent TypeScript scripts; auto-research lacks phase scripts and provider taxonomies; content-eval lacks panel/pillar/voice references; several AI marketing documents reference absent telemetry/version scripts and Python tools; Deepline workflows refer to uncollected `deepline-gtm` contracts; orchestrators refer to unbundled Claude sub-skills and resource trees. Do not fetch or install missing components without approval, provenance checks, and a license review.

## Duplicate, upstream, and overlap review

Exact byte-duplicate groups: **0**. Shared specific claimed resource URL groups: **0**. Shared upstream repositories are reported separately because different skills can share an install collection.

The normalized five-token shingle comparison (Jaccard threshold 0.45, repeated delimited ColdIQ promotional blocks excluded when present) found **1 lexical candidate**: hiring-for-specific-problems versus using-specific-tech-stack, score 0.5387. They share OpenFunnel/authentication/signal structure but target different evidence. Keep both as complementary references while inspecting the shared blocks; do not merge or delete based on lexical similarity.

There are **19 curated functional overlap groups** in [overlap-reviews.json](../catalog/overlap-reviews.json), resolved to stable IDs in [analysis.json](../catalog/analysis.json). They cover ICP/qualification, list building, personalization/LinkedIn, sales/social triggers, GTM strategy/monetization, measurement/analytics/optimization, campaign orchestration/SDR, development/DevOps, content/copywriting, CRM operations, deliverability, and related areas. Each recommendation explains practical differences. The expert-panel document is a preferred conceptual study reference for quality gates, with content-eval/autoresearch as scope-specific alternatives; it still has unresolved dependencies and no activation permission.

This analysis is not exhaustive semantic duplicate detection. Synonyms, renamed upstream copies, and resources whose actual bodies were not imported can still overlap; missing upstream revisions prevent stronger identity claims.

## Codex compatibility

| Assessment | Count |
| --- | --- |
| adaptation_required | 52 |
| compatible_unverified | 8 |
| external_runtime_required | 50 |
| insufficient_information | 48 |

These assessments are conservative static routing categories. Frontmatter/runtime problems take precedence over external-runtime requirements; a record can have both kinds of findings. Eight compatible_unverified documents are candidates for further review, not approved executable skills.

Frontmatter envelope results: 98 valid in the supported subset, 55 missing, 4 invalid, and 1 unsupported YAML case. The invalid cases include content-eval, clone-site, and lead-dossier (telemetry preambles precede/misplace metadata) and zapmail-domain-setup-public (missing name). Experiment-design uses plain-scalar syntax outside the narrow parser's accepted subset; further YAML review is pending, not a claim that the file is invalid YAML. Ten frontmatter names differ from their collection directory slugs; these are annotated for future routing/naming review without changing instructions.

Safety findings include startup telemetry/version commands, Claude-specific Task/Team tooling, hardcoded local/placeholder paths, paid enrichment/search, account modifications, purchases, automated outreach/deployment, and a preset external campaign destination. The domain-health-check document contains a destructive deletion proposal. No such action was followed. Evidence may describe either an action or its prohibition; a keyword hit alone is not a risk verdict. Imported defaults and account identifiers must not be reused as this workspace's authorized configuration.

## Provenance, licensing, and permission gaps

48 records explicitly claim a creator and a ColdIQ original-source link; 110 have no reliably established creator/source URL. The registry distinguishes the requested Michael Saruggia aggregator candidate, locally claimed ColdIQ aggregation, unresolved imports, and 14 upstream GitHub install-target candidates. None was externally authenticated or fetched in Phase 2. A body provider URL is retained as evidence, not promoted to author provenance.

Every record's license/use/redistribution status remains needs_review. No repository/file license evidence was available in the collected companion material. Existing imports are preserved locally as requested; uncertain rights block further redistribution/publication or operational approval until reviewed. Approval covering one author must not be extended to unrelated third parties.

No third-party code was executed, external site fetched, packages/CLIs/MCP servers installed, accounts connected, paid APIs called, or company/client datasets accessed. The only network operation in this phase was reading the selected repository's current main branch through its existing Git access. No raw credentials were requested or stored.

## Catalog and maintenance implementation

Schema version 2 upgrades the previously empty version 1 catalog; useful existing fields are retained and evidence, paths, hashes, classifications, activation status, and structured security fields added. The upgrade is documented in [catalog/README.md](../catalog/README.md).

Generated: skills.json, sources.json, analysis.json, index.md. Authored inputs: overlap-reviews.json and review-notes.json. Historical evidence: phase-2-baseline.json and path-migrations.json. Human notes persist separately and never automatically promote a skill or override static evidence.

The original standard-library tool supports generate, validate, and search. It reads imported text as data. Generation changes only generated catalog outputs; validation is read-only. No dependencies are installed. See [maintenance](catalog-maintenance.md), [source intake](adding-sources.md), and [activation review](skill-review-and-activation.md).

## Validation and practical limits

Required local checks: full file/catalog coverage, unique stable IDs, canonical paths/categories, no duplicate library prefix or malformed names, correct hashes, resolving relationships/source IDs, parseable JSON, no active imports, a limited credential-pattern scan, and byte/size preservation against the original Git commit. A new branch isolates changes from main.

Regression tests deliberately corrupt hashes, IDs, coverage, relationships, source bytes, and activation state in temporary copies. Parser checks cover malformed metadata, multiline descriptions, upstream attribution boundaries, and reference-role/path extraction. The credential test uses a fictional token and verifies that findings do not expose its value.

The credential scan covers common recognizable patterns, not every possible secret. No pattern findings does not prove absence of all credentials. Runtime execution, full YAML grammar, external resources/provider availability, price claims, source authenticity, and legal permissions are not validated.

See [the validation record](phase-2-validation.md) for actual final command results, repeatability, and diff checks.

## Decisions and smallest next steps

1. Review the migration map and catalog classifications before approving any push or publication. Nothing is activated.
2. Pick one low-dependency study candidate, such as offer-definer or value-prop-lister. Verify its original source, applicable license, and exact revision before any operational use.
3. Define one fictional-data trial, then obtain explicit approval for its execution and any necessary adaptation/dependency access. Do not begin with automated campaign launches, purchases, CRM merges, or mailbox/domain deletion.
4. Resolve one missing companion/provenance gap at a time. A future activation task must explicitly change the inactive-only validation policy after the selected skill passes its approved review/test process.
