# Catalog maintenance

Run these commands in the cloud checkout (no packages required):

```bash
cd /workspace/my-gtm-workspace
python3 scripts/catalog.py generate
python3 scripts/catalog.py validate
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

`generate` reads every skill-like file as text and rewrites only the four generated catalog files. It never executes imported instructions, installs dependencies, activates skills, or changes source files. `validate` is read-only; it exits nonzero on detected problems. Tests use temporary copies and fictional data, not the real source library.

## IDs and imports

Existing records retain their IDs. A new record gets an ID derived from its initial canonical path. IDs do not change when content changes at the same path; content hashes record the change. Do not edit generated records as a normal metadata workflow: generation replaces extracted/static fields.

For an approved future move, preserve the ID by updating that record's `path` in the existing catalog before generation. Update the old-to-current entry in `path-migrations.json` for a Phase 2 baseline resource, then regenerate. Original paths, baseline hashes, and baseline commit stay unchanged. Do not make two canonical files share one ID. New import content should retain its own original hash and source evidence in review notes; the Phase 2 baseline remains a historical snapshot, not a changing list of every future import.

## Human notes and relationships

Add annotations to `catalog/review-notes.json` under `reviews`, keyed by a known stable ID. Example shape (use a real ID from your catalog):

```json
{
  "reviewer": "workspace owner",
  "status": "needs_review",
  "notes": "Original license and a missing helper still need review.",
  "evidence": [],
  "test_result": "Not run"
}
```

Generation preserves each annotation in that record's `human_review` field. It does not interpret a note as approval or promote review/activation states. Put only non-secret evidence there.

Curate functional groups in `catalog/overlap-reviews.json`, including skill slugs, a recommendation, and practical differences. Regeneration resolves stable IDs. Keep both files for distinct capabilities; treat lexical candidates as prompts for review. No deduplication deletes files.

`sources.json` distinguishes claimed aggregator, unresolved provenance, and unverified upstream install targets. New source facts not explicitly present in the original file belong in human review notes with evidence; a later schema change can promote verified provenance into structured fields without rewriting imported instructions. Never treat a generated claim as an independently verified source.

## Validator scope

Checks cover file/catalog correspondence, unique IDs/paths, canonical names, hashes, baseline Git contents and every original migrated file, source and related IDs, no active packages, parseable JSON, generated-file synchronization, and common credential patterns. It detects malformed `SKILL.md` variants and duplicated library directory prefixes.

The scanner cannot prove that no secret exists. Static pattern extraction is conservative and can miss implicit dependencies or include examples. Line evidence and the original content must be reviewed before operational approval. Runtime functionality, external source authenticity, current prices, account permissions, full YAML grammar, and licensing are not tested by this tool.

After generation, inspect `git diff --check` and the diff. Keep changes on a working branch and obtain explicit approval before pushing or publishing.
