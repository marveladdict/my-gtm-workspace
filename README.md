# My Personal GTM Skills Hub

A personal, multi-source library for learning GTM engineering, Clay, research, enrichment, prospecting, outbound, CRM operations, and analytics. Use Codex Cloud through the browser; no laptop installation is needed.

**158 collected skill/reference files, 38 categories, zero active skills.** Being in this library does not mean a resource is safe, licensed, complete, compatible, or connected to any service.

## Try the fictional HarborOps ICP pilot

```bash
python3 -B scripts/hub.py pilot icp-definer
```

This runs an independent local demonstration, not the imported skill. Original execution and activation remain blocked. Read [the pilot guide](docs/phase-4-pilot-guide.md), [the readiness review](docs/phase-4-icp-skill-review.md), and [the actual fictional result](experiments/phase-4-icp-pilot/result.md).

## Use the functional hub now

Ask Codex to run these in the cloud repository, or use the cloud terminal. No installation or account access is needed:

```bash
python3 -B scripts/hub.py discover "I want to build an ICP for a SaaS company."
python3 -B scripts/hub.py plan "Build an outbound strategy for fictional US mid-market buyers."
python3 -B scripts/hub.py learn --track foundations
python3 -B scripts/hub.py demo
```

The hub recommends inactive references, explains dependency gaps, and creates task-specific plans. It never executes or activates collected skills. See [the beginner user guide](docs/phase-3-user-guide.md), [the fictional demonstration](workflows/phase-3-fictional-saas-plan.md), and [technical details](docs/phase-3-technical.md).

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

No third-party code, packages, CLIs, MCP servers, account connections, paid APIs, publishing, or skill activation without explicit approval. Never use company/client data or commit secrets. Unknown redistribution rights require review before any future import or publication. Phase 2 was merged into main through PR #2. Phase 3 was merged through PR #3. Controlled Phase 4 work is on `phase-4-controlled-skill-pilot`; see the delivery handoff for commit/push/PR status. No automatic merge or skill activation is authorized.

Michael Saruggia's website was the first requested discovery source, not the owner of the entire library. Local imports include ColdIQ-labeled pointers and instructions with unresolved provenance. [Source notes](skills-library/sources/michael-saruggia.md) distinguish historical website access from current local inspection.
