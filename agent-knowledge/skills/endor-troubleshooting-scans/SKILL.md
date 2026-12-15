---
name: endor-troubleshooting-scans
description: |
  Use when doing scan pipeline RCA: resolve a project (including app scan-history
  URLs), compare scan pairs (heuristic or user-supplied), pull full ScanResult
  get_logs for selected_toolchains + underlying_errors, search embedded spec.logs,
  diff aggregate metrics, and probe PackageVersion resolution_errors. Do not answer
  ecosystem-degrade questions with status % or error-code histograms alone.
  Summaries include scan_mode (CLI vs Cloud Scan, --quick-scan, local cache flags,
  UseScanProfile, PythonVirtualEnv). Always auto-fetch the attached ScanProfile on
  first project resolve / pull_scan_results and cite toolchain presence +
  configuration (env vars, toolchain_profile pins, provisioned toolchains). Not
  for individual Finding rows or policy validation—hand off to sibling skills
  when deeper analysis is needed.
endorlabs:
  catalog:
    workflow_id: troubleshooting-scans
    module: endorlabs.workflows.troubleshooting_scans
    default_output: .endorlabs/tasks/<slug>-<YYYY-MM-DD>/troubleshooting/
    agent_visible: true
    composition: artifact_chain
    library_entrypoints:
      - endorlabs.Client.ScanResult.list_by_project
      - endorlabs.Client.Project.search_by_name
      - endorlabs.Client.Finding.list_for_context
      - endorlabs.workflows.troubleshooting_scans.common.scanlog_entries_have_content
      - endorlabs.workflows.troubleshooting_scans.common.extract_scan_mode
      - endorlabs.workflows.troubleshooting_scans.assemble_scan_pair_evidence
      - endorlabs.workflows.troubleshooting_scans.acquire_scan_pair_evidence
      - endorlabs.workflows.troubleshooting_scans.acquire_scan_results
      - endorlabs.workflows.troubleshooting_scans.acquire_scan_logs
      - endorlabs.workflows.troubleshooting_scans.search_embedded_scan_errors
      - endorlabs.workflows.troubleshooting_scans.compute_diff
---

# Troubleshooting Scans

Chain CLI steps on JSON artifacts; extend with library imports per [workflow-composition](../../rules/endor-workflow-composition.md). Each step is optional — use the orchestrator for convenience or run modules individually and stop when you have enough signal.

## Scope

**In scope (this skill):**

- Resolve project candidates (name, UUID, **app scan-history URL**).
- Fetch a **bounded** scan-result window and normalized summary metrics.
- **Heuristically** rank adjacent scan pairs **or** build an **explicit user-supplied pair**.
- Search **embedded** `spec.logs` for error signatures (`search_scan_errors`).
- Pull scan logs for selected pair UUIDs (embedded fallback when ScanLog API rows are hollow).
- **Log grain (required for degrade claims):** artifact keys `selected_toolchains.versions`
  (from `Endorctl toolchains selected` / protobuf-text `toolchains`) and
  `underlying_errors[]` (`msg`, `code`, `resolution_error`, `stderr`, `command`,
  `package_name`, `caller`). Pair deltas via `summarize_scan_triage --secondary-scan-logs-artifact`.
- Diff scan-level aggregate metrics into JSON + markdown artifacts (**secondary** to log grain).
- **Library probe:** `PackageVersion.list_by_project(project)` → `spec.resolution_errors` when dependency metrics collapse (secondary after underlying_errors).
- **Per-scan execution mode:** `scan_mode` on fetch/pull summaries (`scan_execution`, `quick_scan`, `use_local_repo_cache`, `use_scan_profile`, `python_virtual_env`, reconstructed `endorctl_flags`).
- **Config allowlist:** `ScanConfig.UseScanProfile`, `ToolChainsConfig.DockerSource` / `DockerSourceUUID` on summaries (`config_allowlist`, `toolchains`).
- **ScanProfile + toolchain config (automatic, required):** `search_projects` and
  `pull_scan_results` always fetch the attached ScanProfile when
  `Project.spec.scan_profile_uuid` is set. Artifacts include `scan_profiles`,
  `scan_profile_checks`, and `scan_profile_agent_checklist`. On each ScanResult
  summary, also read `provisioned_toolchains` from
  `spec.provisioning_result.tool_chains`. **What to check (cite before blaming
  CI-only env):**
  1. Profile attached? (`scan_profile_uuid_set` / `scan_profile_fetched`)
  2. `additional_environment_variables` (enable flags and other scan env)
  3. `toolchain_profile` presence — empty vs language pins
  4. JavaScript pins: `nodejs` / `pnpm` / `yarn` / `rush_version` + `npm_packages`
  5. Provisioned ScanResult toolchains vs profile pins (detect/auto-fill gaps)
  6. `ScanConfig.UseScanProfile` and Python path fields from the scan environment
     even when no profile UUID is attached
- **Dual-scan window:** latest Analytics (`TYPE_ANALYTICS` / `TYPE_ANALYTICS_CHECK`) **and**
  latest full SCA (`TYPE_ALL_SCANS`). Cite Analytics first for profile/config; extract
  manifests from **both** log sets (`discovered_manifests` — path hits usually on full SCA).
- **Manifest extraction:** `extract_discovered_manifests` over embedded `spec.logs` and
  `ScanResult.get_logs` (include DEBUG). Language walks: `Discovering {lang} dependency
  files ...`; path lines: `Found package.json file at: …`, lockfile / maven / requirements
  shapes. See `pull_scan_results.dual_scan_pair`.
- **Evidence order:** Endor app URLs first (scan-history / project), then local artifacts
  when critical. Templates in shipped
  [endor-app-url-templates.md](../../reference/endor-app-url-templates.md).

**Out of scope (use another skill):**

- Tenant-wide **CLI vs Cloud project inventory** (which projects are App vs CLI) → [endor-workflow-reports](../endor-workflow-reports/SKILL.md) (`endor-reports cli-vs-cloud`). Per-scan CLI vs Cloud Scan is `scan_mode` in this skill.
- Listing or triaging individual **Finding** resources → [endor-retrieve-scan-results](../endor-retrieve-scan-results/SKILL.md)
- Policy / exception matching → [endor-validate-policy](../endor-validate-policy/SKILL.md)
- Reachability signal conflicts on a finding → [endor-reachability-provenance](../endor-reachability-provenance/SKILL.md)
- Tenant-wide PRF approximation / PV resolution error report → [endor-workflow-reports](../endor-workflow-reports/SKILL.md)
- New vs resolved FindingLog trend charts → [endor-workflow-reports](../endor-workflow-reports/SKILL.md)
- Fixed vs present at branch/commit, SBOM reconciliation → [endor-sca-findings](../endor-sca-findings/SKILL.md)
- Package introduction paths across manifests/versions → [endor-dependency-provenance](../endor-dependency-provenance/SKILL.md)

Finding counts here come from **`ScanResult.spec.stats` aggregates only** — not `Finding.list`.

## Anti-pattern: status % / error-code rollups

**Do not** answer “did ecosystems degrade?” / ScanProfile migration RCA with:

- `% STATUS_PARTIAL_SUCCESS` or success/failure percentages alone
- Histograms of log `code` values (`dependency-scanning-error` counts) without payload fields
- Embedded `search_scan_errors` regex hit counts as the only evidence

**Required grain before that claim** (placeholders only — never commit customer tenant names):

1. `pull_scan_logs` / `fetch_scan_logs` on the compared scan UUID(s)
2. Read artifact `selected_toolchains.versions` (and pair **Toolchain version delta** when both logs exist)
3. Read `underlying_errors[]` — cite `resolution_error` / `stderr` / `command` / `package_name`
4. Only then relate to `dependency_count_*` / `scan_success` / status

`summarize_scan_triage` puts selected toolchains + underlying errors **above** aggregate status commentary. PV `resolution_errors` remains a secondary probe when dep metrics collapse.

## Entry paths (pick one)

| User gives you | Start with | Skip |
| -------------- | ---------- | ---- |
| App **scan-history** or **project** URL | `search_projects --endor-app-url` or `--scan-result-url` | — |
| **Two specific scans** to compare | `build_scan_pair` → `diff_scans` → `search_scan_errors` | `select_anomalous_scans` |
| “Something regressed recently” (no UUIDs) | `run_troubleshooting_workflow` or heuristic chain below | explicit pair |
| Single scan failed (`PARTIAL_SUCCESS`, etc.) | `search_projects` + `search_scan_errors` on that scan's window | pair diff until baseline known |

Thread UUIDs and namespace from each artifact into the next step; do not re-list projects when JSON already has them.

## When to use this skill vs others

| Symptom / goal | Start here | Then |
| ---------------- | ---------- | ---- |
| Scan failed, metrics spiked, or logs look wrong between runs | **This skill** | — |
| Need CVE/finding rows, filters, branch dedup | [endor-retrieve-scan-results](../endor-retrieve-scan-results/SKILL.md) | This skill if scan *pipeline* regressed |
| Diff flagged `findings_*` counts; need which findings changed | This skill (pair UUIDs from diff) | [endor-retrieve-scan-results](../endor-retrieve-scan-results/SKILL.md) via `Finding.list_for_context(scan)` |
| `dependency_count_total` collapsed / resolution errors | This skill (embedded logs + PV probe) | [endor-sca-findings](../endor-sca-findings/SKILL.md) at branch/sha |
| Tenant-wide PV resolution error patterns | [endor-workflow-reports](../endor-workflow-reports/SKILL.md) | This skill for one scan pair |
| Was this scan CLI or Cloud / `--quick-scan` / local cache / ScanProfile / Python venv? | **This skill** (`scan_mode` + Project profile UUIDs on first resolve) | [endor-workflow-reports](../endor-workflow-reports/SKILL.md) only for tenant-wide CLI vs Cloud inventory |
| Exception policy matches a finding? | [endor-validate-policy](../endor-validate-policy/SKILL.md) | — |
| Reachable dep vs unreachable function | [endor-reachability-provenance](../endor-reachability-provenance/SKILL.md) | — |
| New vs resolved vuln trend (FindingLog) | [endor-workflow-reports](../endor-workflow-reports/SKILL.md) | — |
| Same package, multiple versions/paths | [endor-dependency-provenance](../endor-dependency-provenance/SKILL.md) | — |

## Artifact chains

### Heuristic regression (default)

1. `search_projects` or `resolve_projects` → project UUID + namespace
2. **Profile fetch (automatic on resolve / pull):** `search_projects` and
   `pull_scan_results` fetch the attached ScanProfile. Read `scan_profiles` +
   `scan_profile_checks` (env vars, toolchain presence/configuration). Note
   `disable_automated_scan` / `Project.is_app` / `is_cli`.
3. `fetch_scan_results` / `pull_scan_results` → scan window summary (includes `scan_mode`,
   `config_allowlist`, `toolchains`, `discovered_manifests`, `dual_scan_pair`,
   `scan_profiles`, `provisioned_toolchains` on summaries)
4. **Dual-scan check:** from `dual_scan_pair`, open Analytics app URL first, then full SCA.
   Run `extract_discovered_manifests` on both (via pull summaries or `fetch_scan_logs`).
5. Read `scan_mode.scan_execution`, `use_scan_profile`, `toolchains.docker_source`,
   `python_virtual_env` before attributing runner / Python / App behavior
6. `select_anomalous_scans` → ranked pair (`regression_detected` = score > 0)
7. `search_scan_errors` → embedded `spec.logs` regex hits (signal only; not final grain)
8. `diff_scans` → aggregate metric diff (secondary)
9. `fetch_scan_logs` or `pull_scan_logs` on **both** pair UUIDs → read
   `selected_toolchains` + `underlying_errors` (required before degrade claims;
   index also includes `discovered_manifests`)
10. `summarize_scan_triage` → markdown with toolchain pins/deltas + underlying errors
    (`--secondary-scan-logs-artifact` for pair baseline)

### Explicit pair (user named two scans)

1. `search_projects --endor-app-url <either-scan-url>` → project UUID + namespace
2. **Profile check (same turn)** as above
3. `build_scan_pair --primary-scan-result-url … --secondary-scan-result-url …`
4. `search_scan_errors` (per scan or bounded window)
5. `diff_scans --input-pairs <pairs-json>`
6. **If dep metrics collapsed:** library PV `resolution_errors` probe (below)
7. `fetch_scan_logs` / `pull_scan_logs` / `summarize_scan_triage` as needed

### Dependency-resolution branch

After `diff_scans`, when `scan_success` drops and/or `dependency_count_total` collapses:

1. `search_scan_errors` with patterns like `dependency-resolution|Unable to resolve|sbt|maven|gradle|invalid`
2. Library probe on `Project.get(uuid)`:

```python
project = client.Project.get(project_uuid, namespace=project_ns)
scan = client.ScanResult.get(scan_uuid, namespace=project_ns)
for line in (scan.model_dump(mode="json").get("spec") or {}).get("logs") or []:
  ...  # embedded JSON error lines

for pv in client.PackageVersion.list_by_project(project, namespace=project_ns, max_pages=5):
    errs = (pv.model_dump(mode="json").get("spec") or {}).get("resolution_errors")
    if errs:
        ...  # STATUS_ERROR_BUILD / unresolved.description
```

3. **Python manifest path.** The saved package version does not name the manifest.
   `spec.resolution_errors.*.target_files` is empty, and
   `PACKAGE_MANAGER_TYPE_PIP` covers both setuptools and requirements files.
   On the full scan log, the error
   `Unable to resolve dependencies for package defined in '<relative-path>'`
   carries `manifest_files`. The keys are the manifest basenames that were
   present. Join each key to `<relative-path>` (a root package uses the
   basename alone). Cite those paths. The values are file contents — do not
   copy them into a report.
   Example: directory `.` with key `pyproject.toml` is `pyproject.toml`, not
   `requirements.txt`. Directory `services/billing` with keys `pyproject.toml`
   and `requirements.txt` is both `services/billing/pyproject.toml` and
   `services/billing/requirements.txt`.
   For pip, the keys are whichever of `setup.py`, `setup.cfg`, `pyproject.toml`,
   and `requirements.txt` exist in that directory. Poetry and uv name
   `pyproject.toml` plus their lock file on a different error
   (`unable to create poetry.lock` / `unable to create uv.lock`).
4. **Hand off:** single-project branch/sha → [endor-sca-findings](../endor-sca-findings/SKILL.md); tenant-wide → [endor-workflow-reports](../endor-workflow-reports/SKILL.md)

## Optional stops (artifact chain)

| Stop after | When |
| ---------- | ---- |
| `search_projects` | Resolved namespace + project from app URL only |
| `resolve_projects` | You only needed project UUID + namespace |
| `fetch_scan_results` | Scan window/summary without pair scoring |
| `build_scan_pair` | User supplied both scan UUIDs; skip heuristic pairing |
| `search_scan_errors` | Embedded errors explain `PARTIAL_SUCCESS` or dep collapse |
| `select_anomalous_scans` | Candidate pair UUIDs; skip logs until user confirms |
| `diff_scans` | Aggregate diff enough; no full log pull |
| `fetch_scan_logs` | Log artifact sufficient; skip markdown summarize |
| `run_troubleshooting_workflow --regression-only` | Fast check; skips logs/diff when heuristic score is zero |

### Decision signals

| Signal in artifact | Next step |
| -------------------- | --------- |
| `status: STATUS_PARTIAL_SUCCESS` | `search_scan_errors` before ScanLog API pull |
| `scan_success` ↓ and `dependency_count_total` ↓ | PV `resolution_errors` library probe; Python manifest path from the scan-log `manifest_files` keys, not from `target_files` |
| `scan_mode.scan_execution` / `run_by_system` on fetch summary | Use these; **do not** infer GitHub App or GitHub Actions from checkout paths (`/__w/`, `GITHUB_WORKSPACE`) |
| `Project.scan_profile_uuid` set / `scan_mode.use_scan_profile` | Already fetched in `scan_profiles`; cite env + toolchain presence/config before blaming CI-only config |
| `scan_profile_checks.has_toolchain_configuration` is false | Profile env may still apply; provisioned toolchains come from auto-detect — compare `provisioned_toolchains` |
| Profile `rush_version` / language pin null but enable env set | Treat as detect/provision miss vs profile pin — not “enable ignored” |
| `scan_mode.toolchains.docker_source` / `config_allowlist` | Record DockerSource (`auto-detect` vs profile) before blaming toolchain |
| `dual_scan_pair.analytics_uuid` vs `full_sca_uuid` | Cite Analytics first for config; expect path manifests mainly on full SCA |
| `discovered_manifests.path_count == 0` on full SCA | Pull DEBUG logs via `get_logs`; language_walk alone ≠ missing manifests |
| `scan_mode.python_virtual_env` set | Treat as explicit venv root for SCA; wrong `.../bin` path → discover fails without creating a temp venv |
| `scan_mode.quick_scan` or `use_local_repo_cache` is true | Approximate graphs / Maven `--offline` are expected; compare to a scan without those flags |
| `fetch_scan_logs` `entry_count > 0` but no `error` in text | Re-check embedded `spec.logs`; API rows may be hollow |
| `underlying_errors[]` non-empty or `selected_toolchains.versions` drift | Cite those fields; **do not stop** at `code` histogram or status % |
| `selected_toolchains.source` is null on both pair logs | Note missing `Endorctl toolchains selected` line; still cite underlying_errors |
| `regression_detected: false` but user named two scans | Use explicit-pair path; user intent overrides heuristic |
| Pair differs on `scan_execution` / `quick_scan` | Treat as config mismatch first; tenant-wide inventory still [endor-workflow-reports](../endor-workflow-reports/SKILL.md) |

Artifacts live under `.endorlabs/tasks/<slug>-<YYYY-MM-DD>/troubleshooting/`.
See [workspace-layout](../../rules/endor-workspace-layout.md). Filename
contract:

`{rootTenant}__{objectKind}__{objectUuid}__{purpose}[__timestamp].ext`

## Prerequisites

- Valid authentication in environment variables (`ENDOR_TOKEN` or API creds).
- Read access to project, scan results, and scan logs in target namespace.

## Modules (`endorlabs.workflows.troubleshooting_scans`)

Installed package modules (run with `uv run python -m endorlabs.workflows.troubleshooting_scans.<name>`).

- `search_projects.py`
  - **Preferred entry** from Endor app URLs (`--endor-app-url`, `--scan-result-url`, `--scan-result-uuid`).
  - Traverse-aware `ScanResult.get` when namespace in URL may differ from `--tenant`.
  - **Auto-fetches** attached ScanProfile(s) (`scan_profiles`, `scan_profile_checks`, checklist).
  - Output object kind: `project_search`.

- `resolve_projects.py`
  - Resolves target project candidates by name/UUID (no app URL parsing).
  - Output object kind: `project`.

- `build_scan_pair.py`
  - Builds `scan_result_pairs` JSON for **user-supplied** primary/secondary scan UUIDs or scan-history URLs.
  - Output object kind: `scan_result_pairs` (`pair_mode: user_supplied`).

- `fetch_scan_results.py`
  - Pulls raw scan results and normalized summary rows, including **`scan_mode`**
    (CLI vs Cloud Scan, QuickScan, UseLocalCache, reconstructed `endorctl_flags`).
  - Use `--scan-window` (alias of `--limit`) to bound retrieved scan count.
  - Optional **`--status-filter`** (e.g. `STATUS_FAILURE`, `STATUS_PARTIAL_SUCCESS`) filters client-side after listing.
  - Output object kind: `scan_results`.

- `pull_scan_results.py`
  - Heavier scan-result pull for `summarize_scan_triage` input artifacts.
  - **Auto-fetches** attached ScanProfile into **`scan_profiles`** /
    **`scan_profile_checks`** / **`scan_profile_agent_checklist`**.
  - Adds **`project_profile_refs`**, **`dual_scan_pair`** (latest Analytics +
    `TYPE_ALL_SCANS`, Analytics cited first), **`discovered_manifests`** per
    summary (from embedded logs), **`provisioned_toolchains`** per summary, and
    **`config_allowlist`** / **`toolchains.docker_source`**.
  - App URLs: `project_app_url`, `dual_scan_pair.*_app_url`.

- `select_anomalous_scans.py`
  - **Heuristic** scoring on adjacent pairs. `regression_detected` = selected pair **score > 0**.
  - **`--pair-mode`:** `best-anomaly` (default), `latest`, `adjacent`.
  - Output object kind: `scan_result_pairs`.

- `search_scan_errors.py`
  - Regex search over **embedded** `spec.logs` in a bounded scan window — **run before** `fetch_scan_logs` when status is partial/failed.
  - Output object kind: `scan_error_hits`.

- `diff_scans.py`
  - Compares normalized scan metrics (status, deps, findings totals, ref/sha, **scan_execution / quick_scan / use_local_repo_cache**). Does **not** diff Finding rows or `resolution_errors`.
  - Output object kind: `scan_diff`.

- `fetch_scan_logs.py`
  - ScanLog API via `ScanResult.get_logs`; falls back to embedded `spec.logs` when API returns no rows **or hollow messages** (timestamp/level only).
  - Attaches **`selected_toolchains`** + **`underlying_errors`** (and index fields).
  - Index entries include **`discovered_manifests`** from pulled log text.
  - Output object kinds: `scan_log`, `scan_logs`.

- `pull_scan_logs.py`
  - Paginated full log pull for deep RCA / `summarize_scan_triage`.
  - After normalizing `messages[]`, attaches **`selected_toolchains`** + **`underlying_errors`**
    (do not truncate `json_payload` fields needed for those extractors before enrichment).

- `log_payload_extract.py`
  - Library: `parse_toolchains_blob`, `extract_selected_toolchains`,
    `extract_underlying_errors`, `diff_selected_toolchain_versions`.

- `summarize_scan_triage.py`
  - Markdown triage summary from `pull_scan_results` + `pull_scan_logs` artifacts.
  - Surfaces **Selected toolchains**, optional **Toolchain version delta**
    (`--secondary-scan-logs-artifact`), and **Underlying errors** above aggregate status.
  - Includes Endor app links, profile UUIDs, DockerSource, and discovered manifest paths.

- `run_troubleshooting_workflow.py`
  - End-to-end orchestrator (heuristic path).
  - **`--regression-only`:** `--scan-window 2`, latest pair, skip logs/diff when heuristic score is zero.
  - **`--emit-diff`:** with `--regression-only`, still write diff when regression detected.

## Fast path examples

From app scan-history URL (explicit pair):

```bash
uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.search_projects \
  --tenant <tenant> \
  --endor-app-url "https://app.endorlabs.com/t/<namespace>/scan-history/<scan-uuid>"

uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.build_scan_pair \
  --tenant <tenant> \
  --project-uuid <project-uuid> \
  --primary-scan-result-url "<bad-scan-url>" \
  --secondary-scan-result-url "<good-scan-url>" \
  --timestamped

uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.search_scan_errors \
  --tenant <tenant> \
  --project-uuid <project-uuid> \
  --error-pattern "Unable to resolve|dependency-resolution|sbt|STATUS_" \
  --limit 10

uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.diff_scans \
  --tenant <tenant> \
  --namespace <project-namespace> \
  --input-pairs <pairs-json> \
  --timestamped
```

Heuristic regression from project name:

```bash
uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.run_troubleshooting_workflow \
  --tenant <tenant> \
  --project-name "https://github.com/org/repo" \
  --scan-window 2 \
  --regression-only \
  --emit-diff
```

Tenant-wide error signature search:

```bash
uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.search_scan_errors \
  --tenant <tenant> \
  --all-projects \
  --error-pattern "maven-profiler|dependency-resolution-error|STATUS_FAILURE" \
  --limit 20
```

## Hand off to finding-level drill-down

After diff, use scan UUIDs from the pairs artifact with [endor-retrieve-scan-results](../endor-retrieve-scan-results/SKILL.md):

```python
scan = client.ScanResult.get(scan_uuid, namespace=project_ns)
findings = client.Finding.list_for_context(scan, max_pages=5)
```

Do **not** filter on `context.scan_uuid` — see [resource-discovery contract](../../contracts/resource-discovery.md).

## Interpretation hints

- **Wrong grain:** status % / `code` tallies alone. **Right grain:** `selected_toolchains.versions` + `underlying_errors[]` fields from full `get_logs` payloads.
- Read **`scan_mode`** from `fetch_scan_results` / `pull_scan_results` / `diff_scans` artifacts **before** attributing GitHub App, `--quick-scan`, or a local Maven cache.
- On first project resolve / `pull_scan_results`, **ScanProfile fetch is automatic** when `scan_profile_uuid` is set. Always cite **toolchain presence and configuration** (`additional_environment_variables`, empty vs pinned `toolchain_profile`, provisioned `javascript_tool_chain` including `rush_version` / `npm_packages`) before blaming CI-only env. Namespace-listed profiles that are **not** attached to the project do not apply to the scan.
- `scan_execution: CLI` is `RunBySystem: false`. `Cloud Scan` is `RunBySystem: true`. Missing field is `unknown` — not App. Project `is_app` / `is_cli` is inventory registration — still confirm per-scan `scan_execution`.
- Do **not** infer GitHub App (or GitHub Actions) from runner checkout paths.
- `python_virtual_env` must be the venv **root** (`/path/to/venv`), not `.../venv/bin`.
- `Enables: ["git", "analytics"]` is **not** `--dependencies`. Reconstruct flags from `endorctl_flags` only.
- `quick_scan: true` → `--quick-scan` (approximate SCA). `use_local_repo_cache: true` → `--use-local-repo-cache`; Maven `dependency:tree --offline` needs plugins already in `.m2`.
- `scan_success` drop + `dependency_count_total` collapse → after citing underlying_errors, check embedded logs and PV `resolution_errors` (secondary).
- Compare selected toolchain pins/deltas, then `endorctl_version`, scan status, `scan_mode`, and dependency metrics.
- Use `search_scan_errors.py` with ecosystem-specific patterns as a lead; still pull full ScanLog streams for underlying fields before concluding degrade.
- Empty `package defined in ''` in embedded logs → root build unit (e.g. root `build.sbt` / `pom.xml`).

## Related skills

| Need | Skill |
| ---- | ----- |
| Finding rows for a scan plane | [endor-retrieve-scan-results](../endor-retrieve-scan-results/SKILL.md) |
| Platform toolchain download catalog CSV | [endor-toolchain-catalog](../endor-toolchain-catalog/SKILL.md) |
| Tenant-wide CLI vs Cloud project inventory | [endor-workflow-reports](../endor-workflow-reports/SKILL.md) |
| Branch/sha fixed vs present | [endor-sca-findings](../endor-sca-findings/SKILL.md) |
| Tenant-wide PV resolution errors | [endor-workflow-reports](../endor-workflow-reports/SKILL.md) |

## Recommended defaults

- Fast regression check: `--scan-window 2 --regression-only`
- Full RCA: `--scan-window 30` (or `50` for noisier repos)
- Emit diff in regression-only mode when needed: add `--emit-diff`
