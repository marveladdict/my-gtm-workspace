# Skills catalog

[skills.json](skills.json) is the master list of individual skills and resources. It currently has **zero verified entries**. [sources.json](sources.json) tracks discovery sources separately; a blocked website is not an individual skill.

Search with the GitHub file search or Codex: “Find catalog entries about enrichment.” Each entry follows [the record template](../templates/skill-record.json). Keep stable IDs even if a title changes.

Statuses: **Discovered** (identified, not reviewed), **Reviewed** (assessment recorded), **Ready to Test** (prerequisites established and safe trial defined), **Active** (explicitly approved and available under `.agents/skills/`), **Archived** (retained for history). These are review states, not claims that installation or tests succeeded. Track access and test results separately.

Do not add the general learning recommendations as third-party skills. When a source becomes accessible, verify entries individually before adding them. Use null for unknown facts and record the gap under `incomplete_fields`.
