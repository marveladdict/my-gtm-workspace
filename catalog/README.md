# Catalog guide

Browse [index.md](index.md), search `skills.json`, or run `python3 scripts/catalog.py search <term>` from the repository root. Search matches metadata and evidence, so a provider mention is not proof that the provider is required or connected.

## Records and evidence

`skills.json` contains one record per collected skill-like file. Every record has a stable ID, canonical and original paths, byte size, SHA-256 hash, name/summary, category, claimed creator/source, quality signals with line evidence, local references, provider/tool mentions, relationships, licensing gaps, and an inactive activation state.

Unknown fields remain null or `needs_review`. Extracted attribution is a claim in a local file, not independent verification. Service/tool mentions may be optional, examples, or prohibitions. Read their evidence and source context before deciding what is necessary.

Quality classes are documentation assessments:

- `complete_reference`: the static checks found input, workflow, output, and validation signals, without identified missing/unresolved required companion paths. This is not certification of a complete executable package.
- `external_reference_only`: metadata/description plus an install pointer; implementation is absent.
- `missing_dependencies`: referenced scripts/resources are absent or relevant external setup paths are unresolved.
- `requires_review`: remaining documents need further interpretation; absence of a detected signal does not prove absence of the capability.

Package completeness is a separate field. `standalone_document_candidate` means no required companion gap was detected by these rules, not that every dependency is present. Companion files and paths inside code samples can need human interpretation. Runtime testing has not occurred.

Codex assessments are `compatible_unverified`, `adaptation_required`, `external_runtime_required`, or `insufficient_information`. Even `compatible_unverified` grants no permission to execute. The frontmatter checker supports a small YAML subset and does not substitute for a full YAML parser or Codex runtime validation; `unsupported_yaml` requires further review.

## Maintained files

- Generated: `skills.json`, `sources.json`, `analysis.json`, `index.md`.
- Authored: `overlap-reviews.json` (functional differences), `review-notes.json` (human notes).
- Historical preservation evidence: `phase-2-baseline.json` and `path-migrations.json`. Do not rewrite original hashes to hide changed source material.

`analysis.json` separates exact duplicates, shared specific source URLs, shared upstream collections, lexical candidates, and functional groups. Matching names or shared repositories alone are not duplicates. No resource is automatically deleted or merged.

## Schema version 2 migration

Version 1 had zero entries and a template. Version 2 retains the useful name, description, category, creator, original source, setup, compatibility, license, status, relationship, and local-path fields. It adds stable IDs, hashes, canonical/original paths, evidence, quality/package classification, provenance status, explicit activation status, and generated analysis. `security_considerations` is now a structured evidence object rather than a list. The authoritative version is the root `schema_version`; [the template](../templates/skill-record.json) shows the minimal shape for orientation, not a hand-editing workflow.

Generate, validate, and import using [the maintenance guide](../docs/catalog-maintenance.md). Add evidence-backed review notes separately; generation keeps those notes without promoting review or activation status.
