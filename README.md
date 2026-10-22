# My Personal GTM Skills Hub

A personal, multi-source library for learning GTM engineering, Clay, research, enrichment, prospecting, outbound, CRM operations, and analytics. Use Codex Cloud through the browser; no laptop installation is needed.

**158 collected skill/reference files, 38 categories, zero active skills.** Being in this library does not mean a resource is safe, licensed, complete, compatible, or connected to any service.

## Start here

1. Browse the [searchable skill index](catalog/index.md).
2. Read [the Phase 2 audit](docs/phase-2-audit-report.md) for quality and dependency gaps.
3. Read [getting started](docs/getting-started.md) and [how review/activation works](docs/skill-review-and-activation.md).
4. Use the [fictional starter exercises](experiments/README.md) before introducing external tools.

## Workspace map

| Area | Purpose |
| --- | --- |
| `skills-library/<category>/<skill-slug>/SKILL.md` | Inactive, untrusted collected source material |
| `catalog/skills.json` and `catalog/index.md` | Generated records and a readable master index |
| `catalog/sources.json` | Claimed aggregator/upstream provenance and explicit unknowns |
| `catalog/review-notes.json` | Persistent human annotations keyed by stable ID |
| `.agents/skills/` | Reserved for separately approved active skills; empty of skills |
| `experiments/` | Fictional learning exercises |
| `workflows/` | Candidate combinations; no deployed workflows |
| `docs/` and `templates/` | Guides, audit findings, migration map, and review forms |
| `scripts/catalog.py` and `tests/` | Original local maintenance tool and its regression tests |

## Find and maintain resources

Ask Codex: “Find inactive skills about qualification and show their missing dependencies.” Or use the cloud terminal:

```bash
cd /workspace/my-gtm-workspace
python3 scripts/catalog.py search qualification
python3 scripts/catalog.py validate
```

After approved imports, regenerate with `python3 scripts/catalog.py generate`, then validate. These commands use the Python standard library and never execute imported instructions. See [maintenance](docs/catalog-maintenance.md) and [adding sources](docs/adding-sources.md).

## Boundaries

No third-party code, packages, CLIs, MCP servers, account connections, paid APIs, publishing, or skill activation without explicit approval. Never use company/client data or commit secrets. Unknown redistribution rights require review before any future import or publication. The Phase 2 implementation is on `phase-2-audit-catalog` for review. Branch delivery is separately authorized; see Git history and the delivery handoff for commit/push/PR status. No merge or skill activation is authorized.

Michael Saruggia's website was the first requested discovery source, not the owner of the entire library. Local imports include ColdIQ-labeled pointers and instructions with unresolved provenance. [Source notes](skills-library/sources/michael-saruggia.md) distinguish historical website access from current local inspection.
