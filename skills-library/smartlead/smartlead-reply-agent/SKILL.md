---
name: smartlead-reply-agent
description: Scaffold, configure, deploy, test, and monitor a safety-first agent that automatically replies to first-time Interested leads in one Smartlead campaign using approved responses from a user-provided Google Doc. Use when a user asks to launch, install, operate, troubleshoot, or audit automated Smartlead replies on Railway.
---

# Smartlead Reply Agent

Build a dedicated reply agent from the bundled generic template. Never reuse values from another campaign or deployment.

## Required intake

At every new setup, ask for the following non-secret inputs in one message:

1. Full Google Doc URL containing the approved reply guide.
2. Exact Smartlead campaign name and campaign ID.
3. Smartlead Interested category ID.
4. Smartlead subsequence ID to enter after replying.
5. Railway project, environment, and service names.
6. Whether to start in dry-run mode. Recommend `true`.

Do not ask the user to paste API keys or secrets into chat. Tell them that the secure setup script will prompt privately for:

- Smartlead API key.
- Anthropic API key.
- Optional Smartlead webhook-signing secret.
- Database URL only when the Railway project does not expose a Postgres reference.

## Workflow

1. Verify `railway whoami`. If unavailable or logged out, use the official Railway CLI login flow.
2. Validate the Google Doc structure against [references/reply-guide-format.md](references/reply-guide-format.md). Do not copy its content into the skill or repository.
3. Run `scripts/scaffold-agent.sh DESTINATION` to create a clean deployable application.
4. In the scaffolded directory, link the intended Railway project/environment/service. Confirm the resolved names before any mutation.
5. Run `scripts/configure-railway.sh`. Let the user enter secrets in the terminal; never echo, log, inspect, or repeat them.
6. Deploy with `railway up --detach`, then verify `/health` reports `ok: true` and the expected `dryRun` value.
7. Configure Smartlead to POST reply events to the one-time webhook URL printed by the setup script. Treat that URL as a credential because it contains a secret path.
8. Test in dry-run mode with a dedicated test lead. Verify exactly one eligible first reply is processed, later replies are ignored, duplicate events are ignored, and no email is sent.
9. Ask for explicit approval before setting `DRY_RUN=false`. After activation, test one real lead and inspect recent Railway errors.

## Safety rules

- Never bundle, commit, print, or copy credentials, reply-guide content, campaign identifiers, webhook secrets, database URLs, lead data, or generated replies into public artifacts.
- Keep `.env*` ignored. Send Railway secret values through stdin only.
- Operate on exactly one explicitly selected campaign per deployment.
- Require campaign ID and exact name to match the live campaign at startup.
- Reply only to Interested leads, only when no outbound answer follows the latest reply, and only once per lead.
- Preserve every approved link. Fall back to the approved template if model output fails validation.
- Use bounded polling, sequential processing, exponential backoff, and jitter for Smartlead `429`/`5xx` responses.
- Start in dry-run mode. Do not activate real sending, create webhooks, or alter Smartlead/Railway configuration without explicit approval.
- Do not expose lead email addresses or reply bodies in logs or the final report.

## Operations

For a health check, verify the deployment, call `/health`, and inspect recent logs for `429`, `5xx`, database, model-provider, and failed-job errors. Summarize counts without copying personal reply content.

For upgrades, scaffold into a new directory, diff the generic runtime, preserve only user-supplied Railway variables, run tests, deploy in dry-run mode, and reactivate only after approval.
