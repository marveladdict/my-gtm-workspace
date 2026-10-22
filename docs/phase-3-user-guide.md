# Use your GTM Skills Hub

**Current addition:** this page describes the original planning CLI. Codex can now separately apply reviewed imported Markdown directly in chat. Use `python3 -B scripts/hub.py skill-use icp-definer` to inspect its current scope and see [the application policy](skill-review-and-activation.md). Older activation/redistribution gates below apply to installation/code, not private instruction application.

The hub works now in Codex Cloud. No laptop installation, API key, account connection, or paid service is needed. It finds inactive references and builds plans; it does not run those references.

## Start with the demonstration

Ask Codex: “In my repository, run `python3 -B scripts/hub.py demo` and explain the result.” Or run this in the cloud terminal:

```bash
cd /workspace/my-gtm-workspace
python3 -B scripts/hub.py demo
```

A saved readable example is [the fictional SaaS plan](../workflows/phase-3-fictional-saas-plan.md). Its plan has nine stages, from market understanding to analytics. The fictional company, bounds, inputs, and expected examples are authored teaching data, not researched prospects or results from imported skills. It deliberately leaves budget, proof, and signal selection unanswered.

## Describe a task

```bash
python3 -B scripts/hub.py discover "I want to build an ICP for a SaaS company."
python3 -B scripts/hub.py discover "Find companies hiring for a particular problem."
python3 -B scripts/hub.py discover "Help me create a personalized cold email campaign."
python3 -B scripts/hub.py discover "I want to enrich a lead list using Clay."
python3 -B scripts/hub.py discover "Analyze why my outbound campaign is underperforming."
python3 -B scripts/hub.py discover "Help me design a GTM service package for a client."
```

Recommendations show a name/ID, category, purpose, selection reasons, documentation quality, input evidence, missing resources, service/tool mentions, Codex assessment, and related alternatives. A pointer is just a description and install link; the actual instructions are not bundled. No result is ready to execute simply because it scores highly.

Scores are relative ranking points, not confidence percentages. Intent rules, curated capabilities, metadata relevance, documentation state, and overlap checks inform the ranking. Requests outside this limited vocabulary can return no match. Try a concrete task, exact skill name/slug, or stable ID. The tool does not call a language model.

## Get a workflow plan

```bash
python3 -B scripts/hub.py plan "Run an outbound campaign targeting Series A SaaS companies hiring sales representatives."
python3 -B scripts/hub.py plan "Analyze why my outbound campaign is underperforming."
python3 -B scripts/hub.py plan "Design a GTM service package for a fictional client."
```

These generate different task-specific stage sequences. Outbound planning includes ICP, hiring/buying signals, sourcing, enrichment, quality/email verification, messaging, sequencing, and analytics/experiments. Each step explains inputs, expected artifacts, checkpoints, limitations, fictional exercise options, and external-action boundaries. No step is executed.

“US mid-market” does not silently become a universal employee range. The demo supplies 201–1000 as an explicit fictional choice; without context the planner asks for bounds.

For reusable fictional context, create a JSON object with `fictional: true` and allowed fields from [the example's context object](../examples/fictional-saas.json). Pass the context object alone, not the whole scenario, using `--context /tmp/my-fictional-context.json`. Unknown fields, credentials/account-ID fields, malformed JSON, and invalid sizes are rejected. Never supply company/client data or secrets.

## Browse every collected resource

```bash
python3 -B scripts/hub.py browse
python3 -B scripts/hub.py browse --category clay-workflows
python3 -B scripts/hub.py discover icp-definer
```

All 158 original records are discoverable by exact ID or slug. Natural-language ranking uses the available metadata and may not find every implicit capability. [The full Markdown index](../catalog/index.md) remains available.

## Follow a learning track

```bash
python3 -B scripts/hub.py learn
python3 -B scripts/hub.py learn --track foundations
python3 -B scripts/hub.py learn --track data
python3 -B scripts/hub.py learn --track outbound
python3 -B scripts/hub.py learn --track automation
python3 -B scripts/hub.py learn --track agency
```

Five tracks contain 25 modules. Each gives existing references, an original fictional exercise, a learning outcome, and scope/gap notes. For example, the proposal module clearly states that the catalog has no established dedicated proposal-writing skill; offer references support an original outline exercise only. Read the prerequisite/quality notes rather than treating pointers as complete courses.

## Review a candidate without activating it

```bash
python3 -B scripts/hub.py review offer-definer
python3 -B scripts/hub.py review-template offer-definer
```

`review-template` prints a JSON packet tied to the exact skill ID and content hash. If you choose to save it outside the source library, fill the nine gates with `pending`, `failed`, or `passed` plus non-secret evidence. Check it with:

```bash
python3 -B scripts/hub.py review offer-definer --packet /tmp/my-review.json
```

The checker refuses an incorrect hash, missing gates, or invalid status. Self-reported passed gates cannot clear current catalog provenance/license/resource blockers. Even a complete future packet would only be ready for a separate human decision, never activation. There is no activate, install, execute, send, or connect command.

## Copy or automate the output

Commands print Markdown by default. Add `--json` to get full structured output, including dependency evidence and deferred overlaps. To save an original plan outside the library:

```bash
python3 -B scripts/hub.py plan "Build an ICP for fictional software buyers" > /tmp/my-plan.md
python3 -B scripts/hub.py demo --json > /tmp/my-demo.json
```

These shell redirects save the output; the hub itself does not write files. Do not overwrite collected skills or catalog records.

## Validate and troubleshoot

```bash
python3 -B scripts/hub.py validate
python3 scripts/catalog.py validate
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

A bad context/packet/catalog or unknown ID exits with code 2 and an explanation. An unsupported natural-language request returns an explicit no-match/unsupported result rather than padding with arbitrary skills. If the catalog hash or coverage fails, use the existing maintenance process; do not rewrite baseline hashes to bypass it.

All imported skills remain inactive. External integrations, runtime compatibility, source authenticity, and licensing are not verified by this interface. See [technical details](phase-3-technical.md) and [the activation process](skill-review-and-activation.md).
