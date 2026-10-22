---
name: automated-campaign-full-v1
description: "Run the complete website-to-campaign workflow from one company URL: research the company, produce two 200-word KPI narratives, three ICPs, three buyer profiles, nine ICP-specific value propositions and messaging packets, source 50 distinct companies and 50 verified buyers per ICP with GetLeads, and create three populated paused Smartlead campaigns. Use when the user wants Automated Campaign 1 and Automated Campaign 2 executed as one end-to-end campaign."
---

# Automated Campaign Full V1

Turn one company website URL into three populated, validated, paused Smartlead campaigns without an intermediate user handoff.

## Input

Require one valid company website URL. Accept optional geography, exclusions, language, schedule, subject, sender name, sender-account IDs/tag, and credit cap.

Default when omitted:

- sender: `Mike`;
- subject: `Quick question`;
- timezone: `America/New_York`;
- send window: weekdays, 09:00-17:00;
- maximum new leads: 20/day;
- GetLeads authorization: 300 credits;
- Smartlead result: exactly three `PAUSED` campaigns.

Read `references/full-contract.md` before executing.

## Required Source Skills

Read and follow these files completely:

1. `../automated-campaign-1/SKILL.md`
2. `../automated-campaign-2/SKILL.md`

Treat their referenced contracts and bundled scripts as authoritative. Do not duplicate or reinterpret their schemas.

## End-to-End Workflow

### 1. Preflight once

Confirm `ANTHROPIC_API_KEY`, `GETLEADS_API_KEY`, and Smartlead/Deepline authentication without printing secrets. Check GetLeads health and Deepline authentication concurrently.

Do not rediscover known API schemas unless a live call returns a schema error.

### 2. Research

Run Automated Campaign 1 on the canonical URL.

- Reuse a validated report for the same URL when it is less than 24 hours old unless refresh is requested.
- Otherwise run one Claude research request, validate it, and repair locally.
- Require exactly three mutually distinct ICPs and three mapped buyers.
- Require three value propositions and three `sequence_messaging` objects per ICP.
- Require all nine problem questions and proof statements to be unique, sourced, and specific to their ICP.

Save:

- `research-report.json`;
- `research-brief.md`.

Do not stop for user review when validation passes.

### 3. Build campaign context

Create `campaign-context.json` automatically:

- use supplied sender/schedule fields or the defaults above;
- derive `unique_system` from the researched product mechanism;
- use proof from each ICP's `sequence_messaging`, not one global proof block;
- resolve healthy Smartlead sender accounts from supplied IDs or the requested sender tag;
- when no tag is supplied, prefer healthy accounts previously used for the same sender and leave campaigns paused.

Run:

```bash
python3 ../automated-campaign-2/scripts/validate_inputs.py research-report.json campaign-context.json
python3 ../automated-campaign-2/scripts/build_manifest.py research-report.json campaign-context.json campaign-manifest.json
```

### 4. Source in parallel

Run Automated Campaign 2's fast GetLeads path.

- Run three counts concurrently.
- Start three `search-export` jobs concurrently with `max_per_company: 1` and `max_rows: 50`.
- Apply buyer countries and company HQ countries in the first request.
- Keep only `VALID` work emails, one person per live work-email domain.
- Deduplicate emails globally.
- Use a replacement buffer only for rejected/suppressed records.

Save three company CSVs and three people CSVs.

### 5. Build distinct sequences

Use the mapped `sequence_messaging` object for every step. Each campaign must have:

- message 1: ICP problem/proof/value proposition 1, delay 0;
- message 2: different ICP problem/proof/value proposition 2, delay 7;
- message 3: different ICP problem/proof/value proposition 3, delay 7.

Reject generic copy reused across ICPs. Use `{{first_name}}`, one natural problem question, one result/mechanism paragraph, verified proof, and an interest CTA.

Build Smartlead-native payloads:

```bash
python3 ../automated-campaign-2/scripts/build_smartlead_payloads.py campaign-manifest.json lead-directory smartlead-ready.json
```

### 6. Create Smartlead campaigns

Resolve exact campaign names first and reuse matching paused campaigns on reruns:

- `Smartlead_<Company Name>_ICP_1`;
- `Smartlead_<Company Name>_ICP_2`;
- `Smartlead_<Company Name>_ICP_3`.

Configure all three concurrently by stage: create/reuse, attach senders, save sequences, apply schedule/settings, upload leads, set `PAUSED`, audit.

Do not send internal metadata in Smartlead variants. Send websites as full `https://` URLs. Interpret delay reads through `delayInDays`.

### 7. Final audit

Require for every campaign:

- status `PAUSED`;
- exactly 50 leads and 50 distinct companies;
- exactly three sequences;
- delays `0, 7, 7`;
- distinct ICP-specific copy and proof;
- healthy sender accounts attached;
- stop-on-reply enabled;
- timezone and schedule saved.

Return campaign IDs, names, counts, delays, sender count, credits used, research artifacts, CSV paths, manifest, and execution log.

## Authorization

Explicit invocation authorizes:

- fresh company research;
- up to 300 GetLeads credits;
- creation/configuration/upload of exactly three paused Smartlead campaigns.

Do not request conversational approval within this scope. Platform permission prompts remain controlled by Codex and cannot be disabled by a skill; use reusable narrow permissions when available.

Never activate campaigns automatically. `START` requires a separate explicit confirmation.

## Performance

Target under 60 seconds for the sourcing and Smartlead phase after validated research exists. A fresh deep-research request is provider-bound and may exceed one minute. Reuse fresh validated reports and parallelize independent provider calls.
