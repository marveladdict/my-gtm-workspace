# Add a new source

Send a GitHub repository, website, or individual SKILL.md URL. For example: “Review this source against my catalog and recommend additions. Do not install or activate anything.” Do not include credentials or company/client data.

1. Identify whether it contains Codex skills, generic agent instructions, install pointers, ordinary software, or a mixture. External access that is not authorized remains pending; review supplied local material independently.
2. Verify the upstream owner, original source path, exact revision, and applicable file/repository license before importing content. Aggregators do not grant rights for every creator. If rights are unclear, store approved metadata/links only; do not copy more content.
3. Compare catalog hashes, original resource URLs, names, upstream identities, and functional groups. Shared collection/install command is not proof of duplication. Keep distinct variants with an explicit relationship; do not merge or delete automatically.
4. Explain GTM relevance, inputs/outputs, tools, possible costs, external writes, compatibility, and missing files. Recommend additions and combinations for review.
5. After approval to import, preserve the original bytes under `skills-library/<category>/<slug>/SKILL.md` and place permitted companion resources alongside it. Keep license/attribution evidence. Never put imports in `.agents/skills/`.
6. Run `python3 scripts/catalog.py generate`, then `python3 scripts/catalog.py validate` from the repository root. Inspect the generated source registry and record evidence-backed provenance gaps in human review notes.
7. Record functional comparisons in `catalog/overlap-reviews.json`, add a fictional test proposal, and present the diff. Installation, execution, account connection, activation, pushing, and publishing each need their applicable approval.

See [maintenance](catalog-maintenance.md) for stable IDs, renames, human annotations, and validation. A source mentioned by an install command remains an unverified upstream candidate until inspected with approval.
