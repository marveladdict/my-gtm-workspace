# Troubleshooting

- **Catalog is stale:** run `python3 scripts/catalog.py generate`, then `python3 scripts/catalog.py validate` from the repository root. Read and fix errors; do not alter hashes to make preservation pass.
- **Original content changed:** compare against the baseline Git commit. Stop and investigate. An instruction-body edit needs separate explicit approval; do not silently normalize imported text.
- **A companion is missing:** inspect `dependencies.local_references` in the record. Conditional inputs, generated outputs, and examples are separate from detected missing companions. External/home paths are unresolved, not proof of existence. Do not download or execute helpers without approval and source/license review.
- **A frontmatter check fails:** keep the original content. Record a proposed compatibility adaptation separately. The tool's limited YAML parser may also report `unsupported_yaml` for syntax requiring a fuller review.
- **A website is blocked:** record the observed destination and response. External access is pending in Phase 2; do not bypass the proxy or disable TLS verification. A prior draft allowance does not establish current access.
- **A skill asks to install or connect:** stop that action and explain requirements/costs. Never paste secrets in chat or commit them. Use secure environment settings only after approval.
- **A skill is not active:** intentional. Browsing, cataloging, and review never activate it. See [the activation process](skill-review-and-activation.md).
