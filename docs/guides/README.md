# Guides

SDK how-to and workflows for **consumers** of the package.

- [examples.md](examples.md) — Skill walkthrough and minimal API snippets for a first tenant session.
- [executive-report-packet.md](executive-report-packet.md) — Tenant executive HTML packet (`endor-reports build` or bare `-n`).
- [query-recipes.md](query-recipes.md) — Query vs facade routing and estate join recipes.
- [facade-helpers.md](facade-helpers.md) — Identity lane (`search_by_*`), generated relationship accessors (`list_by_project`, `list_for_context`, `RouteResult`), wire helpers.
- [license-export.md](license-export.md) — Scheduleable MAIN-context dependency + SPDX license join (`endor-license-export`).
- [findings-export.md](findings-export.md) — Scheduleable MAIN-context Finding JSONL export (`endor-findings-export`).
- [scan-profiles.md](scan-profiles.md) — Additive ScanProfile `excluded_paths` sync (`endor-scan-profiles sync-exclusions`; dry-run default).
- `endor-log-export` — Full-row log dump (JSONL/CSV). Flags and sources: [changelog](../changelog.md) and `endor-log-export --help`.
- `endor-sbom` — SBOM import / coverage / export. Playbook: [endor-sbom-management](../../agent-knowledge/skills/endor-sbom-management/SKILL.md); release notes: [changelog](../changelog.md).
- [consumer-ux-list-update.md](consumer-ux-list-update.md) — Filter vs mask vs update_mask; flat kwargs; SDK consumer UX.
- [retrieving-scan-results.md](retrieving-scan-results.md) — Project → ScanResult → Finding; traverse and field-mask.
- [examples/via-shared-lib-exception/](examples/via-shared-lib-exception/) — Portable Rego exception for vulns whose leaf sits under a shared library (`graph.reachable` on `dependency_graph`).
- [examples/finding-age-exception/](examples/finding-age-exception/) — Portable Rego exception for vulnerability findings older than N days (discovery age).
- List performance (scope, traverse, debugging): [contributing/list-query-performance.md](../contributing/list-query-performance.md).

**Scan regression troubleshooting:** Agent skill [endor-troubleshooting-scans](../../agent-knowledge/skills/endor-troubleshooting-scans/SKILL.md) (optional IDE mirror: `.agents/skills/endor-troubleshooting-scans/`); workflows in `endorlabs.workflows.troubleshooting_scans`. Related: [list-query-performance.md](../contributing/list-query-performance.md), [troubleshooting.md](../contributing/troubleshooting.md).

## Custom SAST rules (SemgrepRule)

Author, validate, and import OpenGrep/Semgrep YAML as platform **`SemgrepRule`**
resources. Canonical playbook:
[endor-custom-sast-rules](../../agent-knowledge/skills/endor-custom-sast-rules/SKILL.md)
(`authoring.md`, `syntax-reference.md`, `semgrep-rule-shape-guardrails.md`,
`import-export.md`). Optional IDE mirror: `.agents/skills/endor-custom-sast-rules/`.

Maintainer topics (release CI, estate migration): [contributing/README.md](../contributing/README.md).
