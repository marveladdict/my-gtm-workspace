---
name: track-smartlead-reply
description: Configure a live Smartlead campaign tracker that appends Interested lead replies to a user-selected Google Sheet. Use when the user invokes Track_Smartlead_Reply, track-smartlead-reply, or asks to start routing a Smartlead campaign's interested replies into a spreadsheet.
---

# Track Smartlead Reply

Configure the deployed Track Smartlead Reply service. Ask for exactly two campaign-specific inputs, validate them, then register the tracker.

## Workflow

1. Ask the user for the exact Smartlead campaign name.
2. Ask the user for the full Google Sheet URL.
3. Do not ask for API keys during normal use. Treat missing local service configuration as a one-time setup problem.
4. Run:

```bash
python3 scripts/register_tracker.py \
  --campaign-name "<exact campaign name>" \
  --google-sheet-url "<full URL>"
```

5. Report the resolved campaign name and ID, spreadsheet, webhook ID, and whether the tracker was newly created or already active.
6. If the sheet is inaccessible, tell the user to grant the OAuth-authorized Google account Editor access, then retry.
7. Never print or commit the admin token, Smartlead API key, OAuth client secret, or refresh token.

## Backfill

When the user asks to push historical Interested replies for an active tracker, run:

```bash
python3 scripts/backfill_tracker.py --campaign-id <campaign ID>
```

Report scanned leads, Interested leads, appended replies, duplicates, leads without a reply, and errors.

## One-time local configuration

Read the admin token from `~/.config/track-smartlead-reply/admin-token`. The service URL defaults to the deployed Railway production domain and can be overridden with `TRACK_SMARTLEAD_SERVICE_URL`.

If the token file is absent, stop and explain that the Railway service must be configured once. Do not replace the two-input workflow with repeated credential questions.
