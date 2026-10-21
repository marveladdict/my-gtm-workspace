# Troubleshooting

- **Website returns 403:** the first source failed at the environment proxy's CONNECT step. This does not establish that the website itself denied access. A draft domain allowance was saved; review and save it in environment settings and publish as required. Retry after the runtime configuration changes. Do not disable TLS verification or bypass the proxy.
- **Catalog is empty:** intentional; no individual source skills could be verified. Source discovery records are separate from skill records.
- **Skill does not appear in Codex:** collected skills are inactive. Only explicitly approved compatible skills belong under `.agents/skills/<name>/SKILL.md`.
- **A skill requests credentials or installation:** stop that operation, explain what it needs, and get specific approval. Put credentials only in secure environment settings, never in Git files or chat.
- **No tests or server command:** this repository is a documentation foundation. Review JSON structure, links, and fictional exercise results. Application tests become relevant when approved software is introduced.
