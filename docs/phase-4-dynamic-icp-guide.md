# Give Codex a new fictional business and get a tailored ICP

**Scope update:** this guide describes the independent workshop only. To use original imported icp-definer, follow [the current application policy](skill-review-and-activation.md) and [actual original-skill example](../experiments/imported-icp-application/result.md). The workshop's JSON checks do not govern imported skill use.

Use Codex chat in this repository. You do not need to write segments, select buyer roles, install a package, or provide an API key.

Example request:

> Use $fictional-icp-workshop. This business is fictional: we provide temporary maintenance technicians to regional factories for a few weeks, day shifts only. Generate tailored customer hypotheses, buyers, pains, signals, qualification/exclusion criteria, and evidence gaps. Do not research or take external actions.

The workflow tells Codex to produce the analysis now, using the description. You can replace the business with a completely different fictional offering. If your client does not display/discover the skill, say:

> Read `.agents/skills/fictional-icp-workshop/SKILL.md` and apply that independent workflow to this fictional business: <your description>.

AGENTS.md includes the same routing instruction. Automatic discovery in a fresh cloud task has not been verified; explicit reading/application worked in the current session.

## Expected behavior

Codex extracts supplied facts, quotes evidence, and derives who experiences the problem and who might own the buying decision. It generates only as many distinct hypotheses as the evidence supports, explains why they fit, and labels inferred buyers/signals as hypotheses. It asks useful questions when the offer or customer problem is unclear. It does not silently choose the HarborOps industry bands, budget, or ranking.

Unknown geography, headcount, prices, customers, tools, and commercial results remain unknown unless supplied. A proposed criterion is a hypothesis to test, not a verified fact. The assistant must not browse prospects, access real customer data, connect integrations, send messages, or execute imported skills.

Read [the three actual demonstration responses and evaluation](../experiments/phase-4-correction/README.md). They are captured Codex reasoning from plain descriptions, not Python-generated ICPs or proof of market demand.

## Optional brief helper

```bash
python3 -B scripts/hub.py icp-brief --fictional "Fictional: our software reconciles invoice disputes for exporters; the buyer and country are unknown."
```

This prints the chat invocation. It does not generate ICPs. With `--json`, it emits a brief/hash for recording and evidence checks:

```bash
python3 -B scripts/hub.py icp-brief --fictional "<new description>" --json > /tmp/new-brief.json
```

Give that brief to Codex and request the following response schema if you want machine-readable output. The model does the reasoning; do not load an old example response as the answer to a new request.

## Response schema

Top-level fields, exactly: `kind` = `codex_icp_analysis`, `brief_sha256`, `generated_by` = `Codex conversation applying independent fictional-icp-workshop`, `company`, `facts`, `hypotheses`, `missing_information`, `comparison`, `safety`, and `limitations`.

- `facts`: nonempty list of `{quote, supports}` objects. Every quote must be an exact substring of the supplied brief; supports explains the relevance.
- `hypotheses`: zero to four objects with `id`, `target_customer`, `fit_reasoning`, `buyer_personas`, `pain_points`, `buying_signals`, `qualification_criteria`, `exclusion_criteria`, `evidence`, `assumptions`, and `evidence_gaps`. No duplicate ID or customer profile.
- `buyer_personas`: `{role, job_to_be_done, status: "hypothesis"}` objects.
- `buying_signals`: `{signal, status: "hypothesis_to_verify"}` objects.
- `evidence`: exact quote/supports objects; other list fields contain nonempty text.
- `missing_information` and `limitations`: explicit nonempty text lists. `comparison` explains provisional tradeoffs, or why ranking is not justified.
- `safety`: exactly `{fictional_only: true, external_actions: [], imported_skills_used: []}`.

The [SaaS example](../experiments/phase-4-correction/saas.response.json) shows the shape. A thin description may produce no hypotheses and targeted questions instead of fabricated specificity.

```bash
python3 -B scripts/hub.py icp-check --brief examples/dynamic-icp/saas.brief.json --response experiments/phase-4-correction/saas.response.json
```

The checker verifies schema, brief identity, quote membership, hypothesis labels, and safety declarations. It cannot tell whether a quote logically supports a claim, verify factual truth, authenticate that a model generated a file, or prevent an assistant with external tools from misusing them. The logical evaluation is separately documented and remains a Codex self-review, not an independent audit.

## Preserved boundaries

The imported icp-definer is still blocked, and all 158 collected records are unchanged. No original imported skill is active. The old pilot/adapter and its empty allowlist are retained for history and negative security tests; they are unnecessary for this conversational workflow. Only one original native workflow is made available under the user's corrective request. Its accepted path/hash is checked by the existing validators.

Future use of the imported original still needs its exact provenance, permission/license evidence, and explicit approval. Real data, research, integrations, or external actions need separate authorization. A standalone CLI model runner or automated agent executor is not implemented in this correction.
