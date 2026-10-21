# Adding sources without duplicates

Send a GitHub repository URL, website URL, or individual SKILL.md link. Say whether you want review only or approve specific metadata additions. Never paste secrets or company data.

Example: “Review https://github.com/OWNER/REPO. Classify its contents, compare with my existing catalog, and recommend useful resources. Do not run or install anything.”

For each intake:

1. Read documentation and file listings without executing source code. Identify whether it is a Codex skill, general agent instructions, ordinary software, or a mixed collection.
2. Verify upstream ownership and links; record the exact commit/version when available. Check licenses at both repository and individual-file level.
3. Explain the purpose and GTM relevance, requirements, costs, permissions, security risks, and compatibility. Mark unknowns explicitly.
4. Compare normalized upstream URLs, original skill paths/IDs, revision, and permitted content hashes against `catalog/skills.json`. A mirror should link to the original record; a fork with meaningful changes should be a related variant. Matching names alone do not prove duplication.
5. Recommend additions and possible combinations. After approval, add metadata and permitted materials, update the master catalog, and create functional links where useful.
6. Use the experiment template for an approved exploration. Keep collection, installation, execution, and activation approvals separate.

Codex compatibility means more than a filename: review instruction format, available tools, runtime, interactive requirements, browser access, filesystem assumptions, and credentials. Generic agent instructions may be adaptable, but record adaptations separately and preserve attribution and license conditions.
