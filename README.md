# My Personal GTM Skills Hub

A personal, multi-source library for learning GTM engineering, Clay, research, enrichment, prospecting, outbound, CRM operations, and analytics. Use Codex Cloud through the browser; no laptop installation is needed.

**158 collected skill/reference files, 38 categories, zero active imported skills; one original native workflow.** Being in this library does not mean a resource is safe, licensed, complete, compatible, or connected to any service.

## Get a tailored fictional ICP from Codex

In Codex chat, describe a new fictional business:

> Use $fictional-icp-workshop. Fictional business: we provide temporary maintenance technicians for regional factories, day shifts only, for projects lasting a few weeks. Generate tailored ICP hypotheses and show assumptions and evidence gaps. No research or external actions.

Codex does the reasoning in the conversation using an independently authored native workflow. If the skill is not surfaced in your client, ask Codex to read `.agents/skills/fictional-icp-workshop/SKILL.md` and apply it explicitly. No prewritten segments or paid API are required.

Read [the dynamic ICP guide](docs/phase-4-dynamic-icp-guide.md) and [three observed Codex analyses](experiments/phase-4-correction/README.md). All 158 imported skills, including icp-definer, remain blocked/inactive. The one new native workflow is original to this repository.

## Try the fictional HarborOps ICP pilot

```bash
python3 -B scripts/hub.py pilot icp-definer
```

This legacy command only checks/counts supplied fictional segment hypotheses; it does not perform dynamic ICP reasoning or run the imported skill. Use the native Codex workflow above for a new description. Original imported-skill execution and activation remain blocked. Read [the pilot guide](docs/phase-4-pilot-guide.md), [the readiness review](docs/phase-4-icp-skill-review.md), and [the actual fictional result](experiments/phase-4-icp-pilot/result.md).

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
