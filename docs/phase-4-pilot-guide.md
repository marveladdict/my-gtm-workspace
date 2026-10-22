> Current scope: this page documents the preserved legacy counter-based pilot and its blocked code-adapter path. It does not interpret imported Markdown. Codex can now apply reviewed original icp-definer directly under [the current policy](skill-review-and-activation.md); see [the actual original-skill result](../experiments/imported-icp-application/result.md). Historical adapter approval requirements below do not govern local instruction application.

# Run the HarborOps fictional ICP pilot

Use Codex Cloud; no laptop setup, credentials, account connection, or paid API is needed.

```bash
cd /workspace/my-gtm-workspace
python3 -B scripts/hub.py pilot icp-definer
```

Ask Codex to explain that output. The command runs original local demonstration code using invented HarborOps inputs. **It does not apply the original icp-definer instructions or install a skill.** The legacy adapter remains blocked; reviewed Markdown application by Codex is separately allowed.

## What you will see

HarborOps is fictional operations/customer-support workflow software for US businesses. The example supplies product capabilities, pains, industry hypotheses, employee bounds, buyer roles/KPIs, signals, a monthly budget assumption, exclusion rules, and a value hypothesis.

The adapter validates that information, checks segment geography/industry/size/budget overlap, resolves role IDs, and counts matching capabilities/pains/triggers. It produces three hypotheses and selects up to two for further fictional study. Coverage points are a transparent teaching calculation, not the imported skill's scoring method, market research, or purchase probability. Missing evidence stays labeled.

The supplied example yields growing B2B software teams first and logistics software firms second. Multi-team business services is a lower-coverage alternative. Roles include Head of Customer Support, VP Operations, and COO. Signals are invented hypotheses such as hiring support managers or appointing an operations leader, not events found at real companies.

## Change fictional inputs

The full schema example is [harborops-icp-pilot.json](../examples/harborops-icp-pilot.json). You can make a separate fictional JSON file and run:

```bash
python3 -B scripts/hub.py pilot icp-definer --input /tmp/my-fictional-icp.json --json
```

Required fields are `fictional: true`, `company`, `product_capabilities`, `customer_problems`, `target_countries`, `industries`, `employee_range`, `buyer_roles`, `buying_signals`, `monthly_budget_usd`, `exclusions`, `value_proposition`, and 3–5 `segments`. Segments require unique IDs, labels, industry, two-letter country, employee/budget ranges, needs, pains, role IDs, and triggers. Each role has ID, title, and KPI. Optional `existing_customer_evidence` is null or explicitly fictional text.

Missing required fields return a named checklist. Wrong types, invalid ranges, duplicate IDs, unknown fields, and unresolved roles are rejected. The parser cannot prove that data marked fictional was invented; never supply client/company data or secrets. Text fields are data, not commands.

Read [the actual saved result](../experiments/phase-4-icp-pilot/result.md) or its [JSON record](../experiments/phase-4-icp-pilot/result.json). These record a real run of the independent adapter, not a run of the original imported skill.

## How the approval gate works

```bash
python3 -B scripts/hub.py execute-approved icp-definer
```

This must fail with exit code 2 in the current repository. It is a negative check, not an invitation to enable the skill. The trusted execution allowlist is empty, original rights/provenance are unknown, and readiness is blocked.

A later local-adapter execution would require a single reviewed allowlist entry matching the exact candidate SHA-256, the registered adapter/code hash, fictional-local scope, explicit approval evidence, and a separate current readiness review. Changed source bytes or adapter hashes invalidate prior approval. Reference-only resources, arbitrary adapter names/commands, missing resources, unresolved rights, duplicate approvals, and broader scopes cannot pass. Phase 3 review packets do not count as approvals.

There is no generic Markdown/Python/shell executor, dynamic plugin loading, network adapter, or activation feature. External or consequential actions are rejected outright. They would require a separately reviewed implementation and human confirmation of exact actions, recipients/objects, scope, and costs; a boolean or local packet cannot authorize sending.

The positive approval tests use fabricated temporary fixtures only. They do not create a real repository approval. The trust boundary is reviewed repository code/configuration: a person who can rewrite that code/configuration can bypass policy. This is not an OS sandbox, authenticated approval service, signature system, or guarantee against a malicious local editor. That limitation must be addressed before general agent execution.

## Outbound planning improvements

The existing nine main stages stay intact. Quality now contains separate preparation steps for ICP fit, contact-data validation/deduplication, and email verification. Messaging adds copy review; sequencing adds exact-action human approval. Planning, proposed preparation, and unsupported sending are labeled separately. None of those preparation steps runs a provider or sends a message.

## Validate

```bash
python3 -B scripts/hub.py validate
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Read [the readiness review](phase-4-icp-skill-review.md) before proposing original-skill approval. The next step is evidence and review, not activating more skills.
