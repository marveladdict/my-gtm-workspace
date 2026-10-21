# Experiment 2: clean a fictional prospect sheet

Purpose: learn consistent data and cautious deduplication. No subscriptions, installations, APIs, or account access required.

| Row | Company | Domain |
| --- | --- | --- |
| 1 | ` Example Orbit ` | `ORBIT.EXAMPLE` |
| 2 | `Example Orbit` | `orbit.example` |
| 3 | `Example Beacon` | (missing) |
| 4 | `Example Orbit Labs` | `labs.orbit.example` |

Process: trim outer whitespace and lowercase domains. Flag exact nonempty normalized domain matches for review. Preserve original values and row numbers. Never guess missing domains, strip subdomains, or merge similar company names automatically.

Expected output: rows 1 and 2 form a candidate duplicate group at `orbit.example`; row 3 keeps a missing-domain flag; row 4 stays separate at `labs.orbit.example`. Keep all four records until a person approves a merge. This is an answer key, not a completed run.

Limitations: separate entities may share a domain. Combination: reviewed data can feed qualification and eventually an approved Clay workflow. Ask Codex for a cleaned table and audit notes using only these fictional inputs. Record results with the [experiment template](../../templates/experiment.md).
