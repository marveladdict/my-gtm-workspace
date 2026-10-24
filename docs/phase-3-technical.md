# Phase 3 technical notes

## Architecture and baseline

Phase 2 commit `d6dcd7e0c6a2226396ae9931549a4780447474fb` is an ancestor of main merge commit `9ccf6c07892d58e2e65deeac64723ff1ffbad9e0` (PR #2). Phase 3 starts from that merged state on `phase-3-functional-hub`; its appropriate PR base is `main`.

The existing Phase 2 search/classifications, related IDs, hashes, source/permission gaps, and validator are reused. No imported SKILL.md or Phase 2 catalog record is modified. The hub reads catalog metadata and source bytes only to check hashes; it never interprets imported bodies as executable instructions.

- `scripts/hub.py`: argparse interface and Markdown/JSON output. Read-only commands.
- `hub/engine.py`: catalog integrity checks, intent interpretation, ranking, workflow assembly, learning/review outputs, and Markdown rendering.
- `hub/config.py`: original capability associations, stage contracts, input descriptions, and gate names.
- `hub/learning_paths.json`: original fictional exercises linked to existing skill slugs.
- `examples/fictional-saas.json`: a scenario, fictional context, and explicitly expected examples.
- `tests/test_hub.py`: relevance, unknowns, planning, review gates, malformed data, CLI, and safety checks.

Python standard library only. No server, package installation, database, embeddings, network client, account connection, imported execution, or model call is introduced.

## Explainable retrieval

Phase 4.5 supersedes the general-discovery ranking below with task facets in `hub/discovery.py`, stricter metadata fallback, current-hash usability adjustments and complement protection. Stage-specific planning retains the capability contracts. The historical Phase 3 rules below explain the starting point; see [the current implementation report and reproducible evaluation](../validation/discovery-improvements/report.md) for the resulting behavior.

1. Match a controlled vocabulary of phrases/synonyms to task capabilities. Prioritize diagnostic analytics over the campaign words in a diagnostic request; explicit Clay requirements are retained.
2. Associate catalog records with capabilities through curated slug mappings, Phase 2 categories, and available capability tags. Exact ID/slug/name requests bypass intent filtering so all 158 resources are individually addressable.
3. Add 32/29/26 points for preferred references and 10 for category/tag associations. Associations for the inferred primary task receive weight 2 in general discovery; stage-specific discovery receives weight 1.
4. Add BM25 metadata relevance (k1=1.2, b=0.75, capped at 18 points). Ignore broad common tokens and use name/slug/summary/category/tags rather than large instruction/evidence bodies. With a recognized intent, do not return unrelated lexical-only matches. Without an intent, permit sufficiently informative metadata matches or an exact lookup.
5. Apply a small documentation adjustment: +3 complete reference, -5 pointer, -3 missing dependencies, 0 needs review. Explicit low-dependency requests reduce pointer/missing-companion candidates by another 4; explicit Clay category references get +18 so provider-specific gaps remain visible.
6. Collapse proven matching content hashes/specific source URLs in top results. Defer functionally related variants with identical matched capability sets and show related alternatives; never delete or merge records. Deterministic ID tie-breaks make output repeatable.

Scores are ranking points, not probabilities. These rules provide intent structure and evidence beyond substring search, but they are not broad semantic understanding. The test examples and paraphrases are a regression set, not an independent benchmark. Low-dependency adjustments do not certify offline executability; service mentions can be optional and licensing remains unknown.

## Workflow planning

A supported primary task selects an original, ordered template. Templates cover outbound, ICP, hiring/signals, enrichment, data quality, diagnostics, service design, CRM, deliverability, content, MCP study, and paid-distribution planning. Unsupported tasks return an explicit gap rather than a generic unrelated plan.

Each stage defines an objective, required context fields, expected artifact, and quality checkpoint. Stage discovery retains ranked alternatives before selecting an unused appropriate reference, so general discovery diversity cannot hide a valid option already related to a prior stage. The quality stage adds email-verification support; analytics adds experiment-design support. Hiring requests specialize the signals stage; Clay requests specialize enrichment. If references cannot be selected, the stage reports a gap.

Dependencies and readiness are copied from catalog evidence and interpreted conservatively. The outputs distinguish original local planning capabilities from inactive references, missing packages, external runtimes, and unconnected integrations. No tools are checked live, no accounts accessed, and no claims of completed GTM work are made.

Only explicit US/United States text provides a geography hint. Mid-market employee bounds remain unknown until supplied. Context accepts a fictional-only, bounded JSON schema and rejects unexpected fields, invalid numbers/ranges, booleans as integers, and empty/oversized values. It cannot verify whether a user mislabeled private data as fictional; only provide invented data.

## Review mechanism and safety

A packet binds nine review gates to one stable ID and current SHA-256: source, rights, dependencies/companions, Codex compatibility, security, account permissions, costs, fictional tests, and explicit activation approval. Gates contain status and non-secret evidence. Missing/wrong-revision packets fail closed.

The packet is self-attested, not authenticated approval. Current unknown catalog licensing/provenance and unresolved companion paths remain blockers even if a packet claims every gate passed. The checker never writes the packet, changes catalog state, or activates a skill. A later activation feature would need a separately reviewed state model, verified evidence, explicit approval, and corresponding Phase 2 policy/test changes.

The loader checks schema, unique IDs/paths/slugs, actual file coverage, containment, hashes, relationships, and inactive metadata/active area. The CLI validate command additionally reuses the full Phase 2 validator. Rendering escapes raw HTML, terminal control characters, and table delimiters. Rendered source excerpts remain untrusted data, not instructions to the assistant.

## Limits and next extensions

Some requirements are implicit and not captured by the Phase 2 static dependency extractor. Missing resources, unverified licensing, and Claude-specific tools remain real blockers. No imported resource has been runtime-tested by Phase 3. Learning exercises and expected examples are original teaching material, not invented upstream features.

Improve synonym coverage and curated associations when real held-out tasks expose ranking failures. Add evidence-backed provenance/permission fields in a separate catalog migration before considering activation. Semantic retrieval is not yet justified by a measured failure set; propose it only if a benchmark shows material gains over these explainable rules. Keep offline operation and approval boundaries intact.
