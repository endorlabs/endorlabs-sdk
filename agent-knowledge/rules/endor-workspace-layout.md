---
id: endor-workspace-layout
tags: [workspace, artifacts, sessions]
summary: >-
  Write workflow artifacts under .endorlabs/reports/, .endorlabs/tasks/<slug>-<date>/<activity>/,
  or flat .endorlabs/tasks/<activity>/; not repo-root .tmp/.
---

# Workspace layout

Run outputs and agent-written files belong under **`.endorlabs/`**
(gitignored). Do **not** write session/triage debugging artifacts or ad-hoc probe
scripts to repo-root `.tmp/` unless the user explicitly requests that path.

## Layout

```text
.endorlabs/
  _cache/                          # init(): context.json, sdk/, openapi.json
  reports/
    <slug>-<YYYY-MM-DD>/           # executive HTML (endor-reports default build)
    patches/<slug>-<YYYY-MM-DD>/   # patches-only HTML
    <subcommand>/…                 # CSV/canvas (duplicates, login-count, …)
  tasks/
    <slug>-<YYYY-MM-DD>/           # tenant-day bucket (UTC date)
      estate/                      # endor-estate IR (data/, ir/, viz/, logs/)
      troubleshooting/
      projects/
      logs/
      relationships/
      …
    <activity>/                    # no tenant-day (inventory/, parity/, scratch/)
```

**`<slug>`** = `namespace_path_slug(namespace)` — `tenant.child` → `tenant_child`.

**Day suffix:** UTC `YYYY-MM-DD` (API day-grain parity). Same slug+date ties
`reports/<slug>-<date>/` to `tasks/<slug>-<date>/`.

SDK helpers: `report_packet_dir()`, `task_activity_dir()`, `flat_task_dir()`,
`default_reports_subdir()`, `project_workspace_dir()`.

## Activity segments (not timestamps)

| Workflow | Activity / path |
|----------|-----------------|
| `endor-estate` pull/analyze | `tasks/<slug>-<date>/estate/` |
| Troubleshooting scan RCA | `tasks/<slug>-<date>/troubleshooting/` |
| `endor-agent-context` | `tasks/<slug>-<date>/projects/<slug>_<timestamp>/` |
| `endor-log-export` | `tasks/<slug>-<date>/logs/` |
| `endor-license-export` | `tasks/<slug>-<date>/licenses/` |
| `endor-findings-export` | `tasks/<slug>-<date>/findings/` |
| `endor-scan-profiles` | `tasks/<slug>-<date>/scan-profiles/` |
| Relationship map | `tasks/<slug>-<date>/relationships/` |
| Semgrep inventory (no tenant) | `tasks/inventory/` |
| Packet parity (maintainer) | `tasks/parity/<slug>-<date>/` |

## Filename conventions

- Troubleshooting artifacts: `rootTenant__objectKind__objectUuid__purpose[__timestamp].ext`
- Project bundle: `<slug>_YYYYMMDDTHHMMSSZ/` under `projects/`
- Same-day reruns share the tenant-day folder; use `__purpose` / optional `__timestamp` where supported

## Agent scratch (optional)

Ad-hoc probes may use `tasks/scratch/` (scripts, markdown). Do not commit under `docs/`.

## Agent rules

1. **Project workflows** — default under `tasks/<slug>-<date>/projects/` (or `--output-dir`).
2. **Report deliverables** — `reports/`; session work — `tasks/<slug>-<date>/<activity>/`.
3. **Temp scripts** — `tasks/scratch/`; never commit to `src/` or repo root.
4. **Do not** assume `.endorlabs/` exists; create parent dirs before writing.
5. **Gitignore** — consumer projects should ignore `.endorlabs/` (`uv run endor-context --print-gitignore-line`).
