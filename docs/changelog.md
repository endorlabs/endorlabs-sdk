# Changelog

User-facing **Added**, **Changed**, and **Breaking** entries for each release.

**Maintainers:** append to **`## Unreleased`** in the same PR as user-visible changes; use the intake block in [`.github/pull_request_template.md`](../.github/pull_request_template.md). At release, rename Unreleased to `## X.Y.Z` and reset empty subsection headers — [contributing/release-publishing.md](contributing/release-publishing.md). Policy: [agent-knowledge/rules/endor-changelog.md](../agent-knowledge/rules/endor-changelog.md). Do not duplicate breaking-change tables in separate `docs/` files.

## Unreleased

### Added

### Changed

### Fixed

### Breaking

## 0.7.8

### Added

- `endor-scan-profiles sync-exclusions` — additive ScanProfile
  `excluded_paths` sync (`--from-profile` seed by default;
  `--from-all-profiles` concatenates/dedupes all profiles). Dry-run
  default; `--apply` writes. Library:
  `endorlabs.workflows.scan_profiles`.

### Changed

- Align generated models and ship artifacts to endorctl 1.7.1344.
- README version-compatibility table removed. SDK semver stays independent of
  endorctl; per-release OpenAPI watermarks live in changelog `Changed`
  footnotes and `src/endorlabs/generated/registry_contract.py` provenance.

### Fixed

### Breaking

## 0.7.7

### Changed

- Scan troubleshooting (`endor-troubleshooting-scans` / `pull_scan_results` /
  `search_projects`) auto-fetches the attached ScanProfile and cites toolchain
  presence and configuration (env vars, `toolchain_profile` pins, provisioned
  ScanResult toolchains) in triage artifacts and summaries.

### Added

- `client.AgentHookEvent` (list-only) for Agent Governance Policy Violations
  (wire `agent-hook-events`; live GET-by-UUID returns 501). `endor-log-export
  --source policy-violations` uses the facade. Related:
  `client.AgentHookPolicyDefinition`, `client.AgentHookSettings`.
- `client.PackageFirewallPolicy` for namespace Package Firewall policy config
  (distinct from `PackageFirewallLog` audit events).
- Public gap facades: `SecretRule`, `EndorIgnoreEntry`,
  `ProvisioningResult` (includes nested `spec.sandbox_config`),
  `ArtifactSignature`, `AISastCustomerContext`.
- Write ops (create/update/delete) on `PackageFirewallPolicy`,
  `AgentHookPolicyDefinition`, `AgentHookSettings`, `SecretRule`,
  `EndorIgnoreEntry`, and `AISastCustomerContext`. `AgentHookEvent` is
  list-only; `ProvisioningResult` and `ArtifactSignature` remain list/get.
- `Project.get_by_name(name, *, namespace=…)` for exact unique lookup in one
  namespace (`NotFoundError` / `AmbiguousError`). Prefer over
  `search_by_name(...)[0]` for write targets.
- `RouteResult.first()` and `RouteResult.exactly_one()`; `.single` deprecated.
- `FacadeDescription.route_selection` exposes relationship selection bases
  (e.g. context vs UUID vs package-match).
- `Client.VectorStoreQuery.create()` accepts `query_embedding` for a precomputed
  query vector (`list[float]`). Flat `query_embedding=` merges into an existing
  `spec=`; invalid types raise before transport.

### Changed

- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1324).
- `endor-log-export --source policy-violations` / density probes filter with
  `spec.has_policy_violation==true` (true violation subset, not the full
  AgentHookEvent stream). Archival export keeps wire JSON keys (no
  model_dump drop) and writes via temp sibling → replace.
- `describe_resource` / `facade.describe()` method lists intersect registry
  `supported_ops` (list-only kinds no longer advertise get/create/update/delete).
- Generated create reference examples are non-executable guidance
  (`payload=payload`) — no invented flat `name=` or `{...}` set literals.
- Localhost OAuth pages use a procedural marketing CTA forest canvas (~7 KiB
  JS; respects `prefers-reduced-motion`) instead of a static forest raster.
- README quick start uses a known project UUID + `Finding.list_by_project` in the
  owning namespace; rescan/first-match examples moved to the scan-results guide.
- Shipped agent entry (`INDEX.md` / wheel `AGENTS.md`) uses a task index instead
  of requiring a full `bootstrap_paths` read before `Client()`.
- Repo-root `AGENTS.md` is contributor-focused; consumers use the wheel guide.
- `WhoamiResult` field order is `identity`, `authentication_source`, then
  `tenant` so `WhoamiResult("alice", "github")` still binds the IdP source.
- Maintainer release guide: cut PR already bumps version; merge to `main` then
  one `release-tag-publish` dispatch with `publish: true` (TestPyPI / legacy
  dry-run workflows out of the routine path).

### Fixed

- Sparse PATCH requires a non-empty target UUID (no empty→payload fallback);
  mismatched payload `uuid` raises before transport. Field-kwarg
  `update(..., namespace=…)` is forwarded; `payload=` + field kwargs raises
  `TypeError` (mixed forms discarded input).
- Route list accessors mark `truncated=True` when `max_pages` is set so
  `exactly_one` refuses a single visible row that may hide later pages.
- `Project.get_by_name` requires `completeness=="complete"` before accepting a
  singleton (capped/unknown pagination → `AmbiguousError`).
- `endor-log-export` does not replace an existing output file when a successful
  run yields zero rows (preserves prior evidence).
- Pass-through create builders promote flat `spec`/`meta` kwargs (six write
  facades) so `fail_closed=True` with `spec={}` is not dropped by Pydantic.
- `RouteResult.exactly_one()` accepts package-match stitches where `value` and
  a one-element `values` list are the same singleton.
- `Project.get_by_name` rejects caller page caps / nested traverse and paginates
  internally until exhausted or a second match.
- Count responses with a non-empty `list.objects` but no `total`/`count` raise
  `ServerError` instead of returning `0`.
- `Client.<Kind>.update(..., update_mask=..., meta_description=...)` no longer
  silently ignores field kwargs; combining an explicit mask with convenience
  kwargs raises `TypeError` (use one style or the other).
- Resources with empty generated `immutable_fields` (e.g. new write facades)
  can `update()` again — empty list is not treated as missing metadata.
- Raise optional `igraph` floor to `>=0.11.8` so lowest-direct CI on Python 3.13
  does not resolve the broken `0.11.6` wheel (`Graph.degree` SystemError).
- `promote_create_kwargs` / `VectorStoreQuery.create`: flat `spec_fields` merge
  into an existing `spec=` (no silent drop); `query_embedding` must be
  `list[float]`.
- List/count parsers raise on malformed `list.objects` (non-array) instead of
  reporting a complete empty page or a silent `0` count.
- Grouped list pagination reuses list cursor guards (repeated `next_page_id`
  stops; honor `max_pages`).
- Concurrent `list(traverse=True)` dedupes namespace names before fan-out.

### Breaking

- `PackageManager.create(..., tenant_meta=…)` is rejected (`TypeError`). The
  create body no longer accepts `tenant_meta` (OpenAPI). Pass `namespace=` (or
  set `Client(tenant=…)`) for the wire namespace instead.

## 0.7.6

### Added

- `endor-reports depr-coverage` and `depr-progress`: tenant-wide
  dependency-resolution (DEPR) coverage EXEC and multi-checkpoint progress
  reports (dated JSON + Markdown + HTML). Playbook:
  `agent-knowledge/workflow-reports/endor-depr-coverage/`.
- **Client identity contract:** default branded `User-Agent`
  (`endorlabs-sdk/<ver>`), `x-endor-caller` / `x-endor-caller-version`, and
  optional `x-endor-op-comment` via `ClientIdentity` (`sdk`, `workflow`,
  `custom`). Normative text in [contracts.md](contracts.md#client-identity) and
  shipped `contracts/client-identity.md`. Injected `http_client` headers are
  preserved when already set; hosts must not forge `endorctl` caller identity.
  `endor-reports` uses `ClientIdentity.workflow("endor-reports")`.

- Data-first reachability library: `acquire_reachability_context(client, …)`
  returns typed evidence without file I/O; CLI writes via
  `write_reachability_context`. Pure
  `assemble_scan_pair_evidence` for host-injected scan-pair roles, log
  outcomes, and `compute_diff` (concurrency stays unknown unless supplied).
- Host-facing list pages and transport controls (SDK-002/003): public
  `ResourcePage` / `PageCursor`, facade `list_pages` / `APIClient.iter_pages`
  with stop reason and completeness (`complete`|`capped`|`unknown`);
  `max_items` global budget; injectable `http_client`, `credential_provider`,
  `deadline_seconds`, and `cancel_event` (`DeadlineExceededError` /
  `RequestCancelledError`). Empty non-complete pages do not prove absence.
  Relationship twins: `list_pages_by_project` /
  `list_pages_for_context` and `RouteExecutor.execute_pages`.
  Relationship routes fold `page_size` / `sort_by` / related options into
  `ListParameters` (fixes ignored raw kwargs on UUID-field edges).
- `acquire_scan_results(client, …)` data-first scan window (SDK-006);
  troubleshooting CLI writes remain optional adapters.
- `acquire_scan_logs(client, …)` paginated ScanResult log acquisition with
  typed `log_outcome` (SDK-006/007); `pull_scan_logs` CLI writes optionally.
- `search_embedded_scan_errors(client, …)` data-first embedded `spec.logs`
  pattern search (SDK-006).
- `endorlabs.describe_resource(attr_name)` offline facade description with no
  `Client` / auth (SDK-003). `describe_filter_fields(attr_name)` curated field
  paths + enum snippet pointer (SDK-009).
- Facade `describe` / `describe_resource` route methods include
  `list_pages_by_project` / `list_pages_for_context` when the matching
  route-contract list edge exists (not advertised for kinds without a
  scan-plane partition).
- Host-integration contract suite:
  `tests/unit/hosting/test_host_integration_contract.py` (portable hosting
  surfaces — pages, transport, acquires, describe/filter discovery, typed
  receipts; hosts may re-run against a pinned SDK revision).
- `client.SupportedToolChainVersion.list` custom facade for the platform
  toolchain catalog (default `system` namespace); toolchain CSV export no
  longer uses `Client._client`.
- `V1Bom.dependency_graph` adjacency entries accept package-coordinate
  strings or objects (SDK-005 wire fidelity).
- `read_scan_dependency_receipt` typed surface (SDK-001): returns
  `status="unavailable"` until a platform digest read path exists — never
  invents digests.
- `endorlabs.filters.describe_filter_operators` data-only operator catalog
  (SDK-009). Optional `request_observer` / `observation_correlation` on
  `APIClient` for sanitized attempt/retry/terminal hooks (SDK-010).
- `acquire_scan_pair_evidence(client, …)` (SDK-007) and
  `draft_update_plan` reviewable config drafts with no writes (SDK-008).

### Changed

- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1269).
- **v1 preview:** `endorlabs.workflows` (CLIs, reports, estate, exports) will
  leave the core `endorlabs` wheel at **v1.0.0** as a breaking change. A
  successor package (`endorlabs-workflows`) will be released before removal.
  Through 0.x, modules remain importable but are not semver-protected.
  Protected surface: `Client` / `APIClient` and resource facades only.
  README API stability and `workflows` package banner updated accordingly.
- Host budgets are real work caps: `max_items` shrinks request `page_size`
  before fetch; retry/auth backoff is interruptible via `cancel_event` /
  `deadline_seconds`; 401 API-key reauth coalesces per rejected token
  generation. `ResourcePage.owner_namespace` is request scope only.
- Scan-pair / scan-log acquisition re-raises host cancel/deadline errors
  (fail closed). Optional scope/parent/window/order validation on
  `assemble_scan_pair_evidence` / `acquire_scan_pair_evidence`.
- Reachability `*_truncated` flags stay unknown when bounds are not applied;
  scan-result acquires report partial when limits/skips apply.
- `draft_update_plan` rejects from registry ops/read-only fields and
  revision mismatch (not every non-empty patch is `ready`).
- `inspect_predicate` data-only filter compiler inspection; filter field
  discovery includes `field_type`. Toolchain `list_catalog` returns
  normalized choices + completeness. BOM adjacency string length capped
  at 4096 via `validate_bom_adjacency_entry`.
- Report HTML embeds use HTML-safe JSON; select fill uses DOM APIs (A02).
- Findings-export checkpoints carry filter/mask identity; missing artifacts
  invalidate completion; pagination caps are not marked complete (A04/A06).
- Estate finding collect rewrites atomically and schedules independently of
  DM (A05). Call-graph decompress enforces a streaming total-byte cap (A03).
- Pagination observers emit `page` events; terminal observations include
  `deadline` / `cancelled` stop reasons (SDK-010).

### Fixed

- Log redaction no longer leaks the tail of a secret whose value contains a
  quote of the other kind or an escaped quote (for example `'token': "O'Reilly..."`);
  the quoted value now has to close with the quote that opened it.
- `list_for_context` / `list_pages_for_context` without a route-contract edge
  raise `RouteNotApplicableError` (was opaque `RuntimeError`);
  `describe_resource` no longer advertises those methods on kinds such as
  `ScanResult` / `Project`. Client stubs emit context + page twins for all
  contract kinds (e.g. `DependencyMetadata`), not only specialized Finding /
  PackageVersion overrides.
- `list(parent=uuid, namespace=child)` keeps caller `namespace=` when the parent
  has no `tenant_meta` (was silently falling back to the client tenant root —
  broke `acquire_scan_results` UUID + shard namespace).
- Relationship `list_params=ListParameters(...)` merges into wire params;
  `RouteResult.truncated` for parent-list routes no longer treats every
  non-empty `max_pages` result as truncated.
- Flat `APIClient.get_all` raises `DeadlineExceededError` /
  `RequestCancelledError` when a host budget stops pagination (no silent
  partial list). `RouteNotApplicableError` is exported from `endorlabs`.

### Breaking

## 0.7.5

### Added

### Changed

- Query pagination stays on `page_token` (Query Service does not advance
  root or nested lists with `page_id`); facade `list` / `get_all` continue
  to prefer `page_id`. Documented the split; added `next_page_cursor` and
  kept `next_page_token == 0` as terminal.
- Executive report FindingLog burndown queries each tagged or PR-active project
  at that project's namespace (`meta.parent_uuid` equality, `traverse=False`)
  and sums the week buckets. Main path charts stay leaf-namespace aggregates.
  `--workers` defaults to 2. SCA and code burndowns, and the main and PR
  passes, no longer run at the same time. Packet requests send
  `x-endor-op-comment: endor-reports/<version>`. A FindingLog timeout fails
  the slice instead of charting a zero or fanning out per project.
- `init(sync_skills=…)` / `endor-context --sync-skills` mirrors Endor skills into
  `.agents/skills/` and/or `.claude/skills/` (`none|agents|claude|both`; copy only).
  Prefer `both` for max harness coverage. `cursor` remains a deprecated alias for
  `agents` (no longer writes `.cursor/skills/`).
- `client.<Kind>.describe()` includes top filterable `spec.*` paths and points at
  shipped `reference/filter-enum-snippets.md`.
- Tier-0 `INDEX.md` thinned; critical traps, product ontology, and app URL
  templates live under `reference/` and are listed in `MANIFEST.json` →
  `references[]`.
- List-time facade/ops deprecation and empty-namespace `warnings.warn` calls
  also emit via the SDK resource logger.
- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1248).

### Fixed

- Wheel packaging now force-includes `endor-reports` HTML shell assets
  (`endor-logo.png`, `endor-wordmark.png`, `chart.umd.min.js`). Hatchling's
  sdist→wheel path was dropping them, so PyPI installs through 0.7.4 failed
  when copying brand/Chart.js files into report output folders.

### Breaking

## 0.7.4

### Added

- Agent skill **endor-toolchain-catalog** — export platform
  `SupportedToolChainVersion` pins to CSV (versions + provider URLs) for
  ScanProfile / custom build-tool mapping.
- `endor-findings-export` — scheduleable MAIN-context Finding JSONL export per
  project shard (mandatory MAIN + `spec.project_uuid`; no category filter by
  default; default mask none / full bodies). Library:
  `endorlabs.workflows.findings_export`. Guide:
  [findings-export.md](guides/findings-export.md).

### Changed

- Agent Day-0 / skill traps: `from endorlabs import F` (not `endorlabs.filters`), and ScanResult/FindingLog project scope via `list_by_project` / `meta.parent_uuid` (not `spec.project_uuid`).
- Troubleshooting scan RCA: selected-toolchain grain and underlying error
  extract from scan logs (`log_payload_extract`), triage summary sections for
  toolchain pins / deltas, and skill **endor-troubleshooting-scans** updates.
- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1184).

### Fixed

- Scan-log `underlying_errors` extract skips code-only tallies (keep rows with
  narrative fields only).

### Breaking

## 0.7.3

### Added

- `endor-license-export` — scheduleable MAIN-context DependencyMetadata inventory
  plus SPDX license resolve via `PackageLicenseQuery` /
  `BatchPackageLicenseQuery` at the export namespace (no catalog-namespace list),
  one CSV/JSONL per namespace for CI. Library:
  `endorlabs.workflows.license_export`. Guide: [license-export.md](guides/license-export.md).
  UX: keyed JSONL upserts (`JsonlKeyedStore`), `export_summary.json`,
  `--filter`/`--mask`, `--include-license-object`, shared CLI auth flags
  (`workflows.common.cli_client`; also on `endor-log-export`).
- `endor-sbom` / skill **endor-sbom-management** — import via `endorctl sbom import`,
  file-vs-project coverage (`PackageVersion.list_by_project`), list imports, and
  SBOM/VEX export. Client facades: `ImportedSBOM`, `SBOMExport`, `VEXExport`,
  `AsyncJob`. Library: `endorlabs.workflows.sbom`.

### Changed

- Troubleshooting scan RCA: `extract_discovered_manifests` +
  `select_latest_scan_pair_by_type` (latest Analytics + `TYPE_ALL_SCANS`);
  `pull_scan_results` / summaries expose `dual_scan_pair`,
  `discovered_manifests`, `config_allowlist` (`UseScanProfile`,
  `ToolChainsConfig.DockerSource`), and project profile UUIDs. Skills
  **endor-troubleshooting-scans**, **endor-sca-findings**,
  **endor-dependency-provenance** and shipped `INDEX.md` (structured Endor
  app URL templates) updated accordingly.
- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1174).

### Fixed

### Breaking

- Removed `init(sync_skills="claude"|"both")` and the repo-root `CLAUDE.md` /
  `.claude/commands/` generator. Claude Code uses [AGENTS.md](../AGENTS.md);
  skill mirrors remain `sync_skills="cursor"` only.

## 0.7.2

### Added

- `endor-aisast-callgraph` / skill **endor-aisast-callgraph-bridge** — precheck MAIN AI-SAST
  RepositoryVersion + `function_summary` index + MAIN CallGraphData PackageVersion, then map
  AI-SAST seeds onto CG symbols. Optional **safe** BFS via `--path-to` and/or Finding-derived
  package tokens (`--vuln` / `--finding-package`; GHSA/CVE never used as CG URI patterns;
  depth/fanout caps; CG path ≠ Finding reachability). Library:
  `run_aisast_callgraph_bridge`, `resolve_vuln_walk_targets`.
- Executive packet **Main vs PR scope** filter on SCA / SAST FindingLog burndown pages: PR scope uses `CONTEXT_TYPE_CI_RUN` Detected (CREATE) vs Blocked (`FINDING_TAGS_CI_BLOCKER`), ~30d lookback, PR-active projects (CI ScanResult evidence); onboarding adds a PR-active projects toggle.
- `client.HuggingFaceOrganization` (list/get) — tenant inventory of connected Hugging Face orgs/models. Configure via `Installation` (`huggingface_config`) / `endorctl sync-org --platform-source=huggingface`.
- Troubleshooting scan summaries expose `use_scan_profile`, `python_virtual_env`, and `python_global_site_packages` on `scan_mode` (with reconstructed `--python-virtual-env` flags).
- Docs: portable Rego exception examples under `docs/guides/examples/` — `via-shared-lib-exception` (`graph.reachable` on `dependency_graph`) and `finding-age-exception` (discovery age).
- `endor-config-presence` / `endorlabs.workflows.platform.config_presence` — read-only onboarding config presence matrix (boolean + guided checks; tenant and optional project grain). Shipped as standalone skill **endor-config-presence** (not under the workflow-reports router).
- `client.AgentTelemetry` — custom facade for Agents Hub / Agent Kit API call metering (`activity`, `calls`, `iter_calls`). Distinct from Coding Agent Governance `AgentHookEvent` (still x-internal / raw via `endor-log-export --source policy-violations`).
- `endorlabs.workflows.logs.collect_calls_for_principal` — parameterized AgentTelemetry pull filtered by `on_behalf_of` substring (placeholders only in docs/tests).
- Doc freshness guards (`agent-knowledge-verify`, `stale-devtools-paths`, `readme-pypi-links`) and extended `sync_agent_knowledge.py --verify` / `verify_wheel_contents` source checks.
- `Client()` without credentials supports `client.<Kind>.describe()` (deferred auth); API calls still require credentials before first request.
- Wheel packaging gate `verify_wheel_contents.py` and `__init__.py` package roots for `workflows.estate.analyze` / `export` subpackages.

### Changed

- Endor Patches packet defaults and Impact Calculator align to the product
  dashboard: Maven + Fix Available + RF|PRF pull; calculator ranks Crit then
  High with denom = full catalog (not the Available-only view pool).
- Models aligned to platform OpenAPI snapshot (`endorctl` v1.7.1158).
- Agent-knowledge ontology: Threat Center → `MalwareExposure` / `MalwareExposureQuery`; Package Firewall VS Code extensions → `PackageFirewallLog` + `ECOSYSTEM_VSCODE` filter; Agents Hub Agent Kit call log ≠ Policy Violations.
- Agent knowledge INDEX Day-0 trap table (two-column rows), task routing for report CLIs via **endor-workflow-reports**, and consumer AGENTS/template alignment with deferred-auth `describe()` and workspace layout.
- `APIClient` defers credential validation until the first API call when no credentials are configured; `client.<Kind>.describe()` works on a bare `Client(tenant=…)`.
- README PyPI long description uses absolute GitHub URLs; version compatibility table lists **0.7.1**.
- Maintainer docs: corrected devtools paths (`devtools/codegen/`), `endor-reports build`, `troubleshooting/` output segment, estate `workspace_dir_for` import.

### Fixed

- Pre-commit and sync verify guardrails: `MANIFEST.sdk_version` parity, shipped bundle link lint, Day-0 trap table shape, blocking `agent-knowledge-verify`, README PyPI link and stale devtools path checks.
- PyPI wheel omitted `agent_knowledge` subtree paths and hollow `estate/analyze` imports (sdist force-include + runtime bundle validation).
- Release publish action bumped to `gh-action-pypi-publish` v1.14.2 so hatchling Metadata-Version 2.5 wheels upload successfully.

### Breaking

## 0.7.1

### Breaking

- **Local layout:** `.endorlabs-context/` is replaced by flat `.endorlabs/` with `_cache/` (SDK, OpenAPI, `context.json`), `reports/` (CSV/HTML deliverables), and `tasks/<slug>-<YYYY-MM-DD>/<activity>/` (session work). Update gitignore (`uv run endor-context --print-gitignore-line`), `init()` paths, and any hard-coded artifact locations. Executive packet defaults: `.endorlabs/reports/<slug>-<YYYY-MM-DD>/`; patches-only: `.endorlabs/reports/patches/<slug>-<YYYY-MM-DD>/`. Date suffixes use UTC `YYYY-MM-DD` (not `MMDDYY` / `YYYYMMDD`).

### Added

- `SECURITY.md` — vulnerability reporting policy and supported versions.
- `devtools/ship/extract_release_notes.py` — GitHub Release body from `docs/changelog.md` `## X.Y.Z` sections.
- `.github/workflows/model-sync-dispatch.yml` — bot PR when live OpenAPI drifts (dispatch, cron, manual).
- `client.MalwareExposure` (list/get) and `client.MalwareExposureQuery` (create) — tenant-scoped malware blast-radius / exposure facades. Prefer these over OSS `Malware` / `QueryMalware` for customer exposure asks.
- `client.PackageManager` (list/get/create/update/delete) and `client.SystemConfig` (list/get/update) registry facades.
- `endor-log-export` — scheduleable full-row dump of Package Firewall logs (`--source package-firewall-logs` → `PackageFirewallLog`) or Agent Governance Policy Violations (`--source policy-violations` → wire `AgentHookEvent`) for a time window (JSONL or CSV `payload` column; time-slice batched lists). Per-namespace density probe (`probe_log_density` / `--probe-only` / `--discover-namespaces` / `--min-events`) gates multi-NS pulls.
- `endor-reports package-resolution` — tenant-wide main-context PackageVersion resolution CSV plus interactive HTML (unresolved/manifest, dependency resolution, reachability); playbook `agent-knowledge/workflow-reports/endor-package-resolution-report/`.
- Executive packet Endor Patches page (`reports.patches` / `05-endor-patches.html`): reach-weighted Available risk, version heat map, impact calculator; CLI `--patches` / `--patches-only`.
- Executive packet onboarding ScanResult cadence (`reports.onboarding.cadence`): weekly MAIN `TYPE_ALL_SCANS` + CI/PR series (~90d), tag/project leaderboards, analytics toggle; CSV exports `onboarding-cadence-*.csv`.
- Guide [docs/guides/executive-report-packet.md](guides/executive-report-packet.md); README / AGENTS pointers; **endor-workflow-reports** use-case routing for QBR / onboarding / burndown packet.
- Typed `EndorRuleError` subclasses (`rule_id` aligned with MANIFEST bootstrap rules) raise locally with actionable corrections for namespace scoping, list performance, output-shape routing, workflow composition, local context, workspace layout, and portable examples.
- `client.<Kind>.describe()` — live, no-network facade introspection (list params, identity kwargs, routes); prefer over reading the stub. Documented in INDEX step 2 and `resource-discovery`.

### Changed

- **List pagination:** `get_all` / grouped page iterators raise `ValidationError` before a follow-up `page_id` request when sort params are still set (platform rejects sorted `page_id` cursors). Prefer `limit`/`page_size` with `max_pages=1` for N newest rows.
- **Generated resource reference:** per-resource pages include `## User-space access` (customer semantics vs SDK exposure); `resources.md` Limitations column is driven by `model_sync_profiles/resource_user_space.json` for all registry resources.
- **`client.SystemConfig`:** facade exposes **list, get, update** only — create/delete remain on the API but are not SDK user-space (onboard-seeded singleton).
- **`endor-reports` CLI ergonomics:** `-n` may appear before or after subcommands; `ENDOR_NAMESPACE` fallback; new `list` subcommand; grouped `--help` epilog. Several workflow CLIs add `-n` as alias for `--tenant`; reachability defaults `--namespace` to `--tenant`.
- Repo `.gitignore` and consumer guidance use `.endorlabs/` (was `.endorlabs-context/`).
- GitHub Releases use changelog-derived notes (consumer bullets + compare link) instead of auto-generated PR lists only.
- README documents SDK ↔ OpenAPI watermark compatibility; `pyproject.toml` adds Security project URL.
- Release publishing guide: golden-path checklist, TestPyPI RC flow, model-sync bot dispatch contract.
- Runtime and `analytics` optional dependencies use compatible version ranges instead of exact pins, so consumers can co-install and patch `pydantic` / `httpx` / analytics stacks without an unsolvable conflict. CI exercises lowest-direct and highest permitted resolutions.
- Drop the Endor Package Firewall `[[tool.uv.index]]` default from `pyproject.toml` and regenerate `uv.lock` against public PyPI so CI/MDM runners sync without firewall credentials.
- Executive packet **Endor Patches is opt-in**: pass `--patches` (or `--patches-only`) to pull Finding lists; default full packet skips patches. `--skip-patches` is a deprecated no-op.
- Executive packet omits Patches and SAST pages (nav + CSVs) when slices are skipped or unentitled via `EndorLicense`; fail open if the license probe fails.
- Executive packet post-discover slices (cadence, sprawl, SCA, code, optional patches) run concurrently; leaf ScanResult/DM loops and SCA FindingLog∥throughput overlap for wall time without changing filters. Java Maven denom reuses discover leaves (no second `Query.Project.discover`).
- `QueryMalwareSpec` exposes typed `package_names` (version-less package lookup) matching the wire / create-convenience fields.
- Agent docs soft-prefer tenant `MalwareExposure` / Finding / PackageFirewallLog for malware investigations; OSS catalog facades remain callable (`scope=oss` overrides unchanged).
- Executive packet code burndown: **OpenGrep vs AI-SAST** categories (disjoint on `FINDING_TAGS_AI`) share **TP/FP triage facets**; Secrets keeps valid/invalid only.
- SCA FindingLog burndown defaults to **any** reachability (unfiltered counts); reach dropdown keeps RF / PRF / RF∨PRF / unreachable function (dependency-axis facets dropped when RF implies RD).
- Troubleshooting-scans summaries, diffs, and triage markdown include allowlisted `scan_mode` (CLI vs Cloud Scan, `--quick-scan`, `--use-local-repo-cache`, reconstructed flags). Skill **endor-troubleshooting-scans**: read those fields; do not infer GitHub App from checkout paths.
- Endor Patches family rollup: version ``findings`` counts Available + To Request; family ``projects`` unions all version consumers (not Available-only); family ``findings`` is the heat-map total with ``available_findings`` / ``to_request_findings`` breakdowns.
- Tenant-wide Finding lists (`list_findings_tenant`, including Endor Patches / patch-fix) always shard per project — even when every project shares one namespace — so `--workers` parallelizes flat tenants instead of a single `traverse=True` list.
- Executive packet isolates report slices: a FindingLog/SCA timeout no longer aborts the whole CLI; remaining pages still render with `dataGaps` / `reportsMeta`, exit code `1` when any slice failed.
- Packet FindingLog burndown cells escalate on timeout via project shards (`query_operation_group_counts_resilient`, same ladder as chart `query_operation_counts`); leaf matrices pull in parallel; patches reuses packet discover shards.
- Endor Patches risk: stop treating PRF as reachable; tiered multipliers across function and dependency tags (`RF×1.5` > `RD×1.25` > `PRF×1.0` / `PRD×1.0` > else `×0.75`) on milder Crit/High bases (`×2`/`×1`). Cube emits RF/PRF/UF and RD/PRD/UD counts; `reachable` remains RF-only.
- `endor-reports packet` emits INFO stage milestones on stdout (`packet.discover.*`, burndowns, patches, render) via `endorlabs.workflows.reports.logging` (`get_resource_logger` + `RedactingFilter`); optional `--log-level` / `ENDOR_LOG_LEVEL`.
- Refresh model-sync ship surface from upstream OpenAPI (endorctl watermark 1.7.1133).
- Patch-fix report and executive packet patches pulls exclude dismissed findings (`spec.dismiss != true`), matching the product findings UI exception filter. Counts drop relative to earlier runs on tenants that use finding exceptions.
- `endor-reports packet --patches-only` writes only `05-endor-patches.html`, the patches CSVs, and a patches-scoped `README.txt`. Earlier runs also emitted pages 01–04 and header-only CSVs from a cube that never held those slices, so the output looked broken rather than intentionally scoped.
- Executive packet cubes carry the SCA burndown slice once under `scaBurndown`; the duplicate `findingsBurndown` copy is no longer written (readers still accept it on older cubes). Cuts roughly a quarter of `packet.cube.json` on large tenants.
- Executive packet onboarding page: replace weekly registration bar with MAIN/CI scan cadence; project-tag filter scopes registration, hierarchy, and cadence ranks.
- FindingLog burndown severity matrices include Medium/Low; HTML severity control uses cumulative “and higher” thresholds (default High and higher).
- `endor-estate patch-fix-report` groups on the vulnerable library current version (same grain as the Endor Patches packet). Upgrade-impact ``upgrade_list`` rows are no longer the CSV key; ``patch_version`` is blank unless filled from another field.
- APIClient log redaction expands credential key coverage and scrubs `token=` query shapes in `_redact_log_data` (defense in depth alongside `RedactingFilter`).

### Fixed

- FindingLog unsplit CREATE/DELETE queries (`findings-trend` and timeout splits) use the same Critical–Low set as packet matrices; timeout fallbacks no longer drop Medium/Low.
- Query ``reference_count`` / ``reference_total`` keep an explicit zero from ``aggregation_count`` / ``count`` instead of falling through to ``list.response.total``.
- Endor Patches packet and `endor-estate patch-fix-report` group on ``target_dependency_package_name`` + version (product dashboard grain). ``upgrade_list`` is not a family key and no longer drops findings.
- Endor Patches HTML no longer labels the packet denom as the product UI default; heat-map reach prints RF and PRF separately. Packet Available is any reachability; the product dashboard header is RF or PRF. CSV ``reachable`` remains RF-only.
- `GroupBucket.count` / `count_from_wire` / `group_bucket_count` read ``aggregation_count.count`` (Finding and DependencyMetadata ``list_groups`` wire). Query ``reference_count`` uses the same parser. Using ``bucket.count`` no longer returns 0 on grouped buckets.
- FindingLog timeout escalate: treat httpx ``timed out`` as timeout, shard by ``meta.parent_uuid`` (not ``spec.project_uuid``), and skip a timed-out project shard instead of aborting the merge.
- Executive packet pages 01–04 use the same brand → nav → title chrome order as Endor Patches; page meta and footer no longer echo the schema string (it remains in `data/packet.cube.json`).
- Executive packet onboarding, version sprawl, SCA/SAST burndown, and Endor Patches pages state when a slice is missing instead of rendering empty charts and tables with no explanation.

## 0.7.0

### Added

- `endor-reports` unified CLI with subcommands for all tenant report workflows: `packet`, `parity`, `duplicates`, `cli-vs-cloud`, `login-count`, `credential-expiry`, `auth-policies`, `ci-endorctl`, `findings-trend`, `prf-analysis`.
- `endorlabs.workflows.reports` layout: `analyze/` → `export/` → `bundles/`, plus portable `parity` helpers comparing packet cubes to gitignored scratch baselines.
- Executive report packet HTML uses Endor black/green branding with bundled logo assets.
- FindingLog multi-series helpers on `endorlabs.workflows.findings.finding_log_trends`: `query_severity_reach_series_cell`, `query_severity_reach_matrix`, `sum_series_cells`, and related rollup utilities (shared by the report packet and chart workflows).
- New `endor-estate patch-fix-report` subcommand and `endorlabs.workflows.findings.build_patch_fix_report` library entrypoint: findings fixable by a patch, aggregated by package name + current version (mirrors `export-version`'s sort order). Default `--gate any` fetches the union of the Endor Patch catalog (`spec.fixing_patch.endor_patch_available`) and the fix-available tag; narrow with `--gate endor-patch` or `--gate fix-available`. Upgrade targets come from `spec.fixing_upgrades.upgrade_list` on the same Finding.

### Changed

- Executive packet SCA burndown renamed (`scaBurndown` / `03-sca-burndown.html`; legacy `findingsBurndown` still accepted).
- Executive packet SAST / AI-SAST / Secrets FindingLog burndown (`codeFindingsBurndown` / `04-sast-burndown.html`) with shared category-spec path; `endor-reports upsert-code-findings` rebuilds only that block.
- Workflow report scripts under `agent-knowledge/workflow-reports/*/scripts/` removed; report CLIs and libraries live in `endorlabs.workflows.reports`.
- `finding_log_trends.query_operation_group_counts` is public (was `_query_operation_group_counts`); report-packet burndown uses the shared severity×reach API instead of a private import.
- Findings burndown tag series use `meta.parent_uuid is_in` FindingLog pulls (one matrix per tag×path at the tenant with traverse; parallel `--workers`, default 24). Path series remain leaf-namespace aggregates; PR-active paths use is_in over the allowlist. Default `--min-projects` is `1` (display filter only).
- `query_operation_group_counts_resilient` uses `traverse=True` whenever `parent_uuids` is set (including single-UUID) so child-namespace projects are included from a tenant/parent path.
- Findings burndown HTML shows signed gap differentials (e.g. Widening (+240) / Narrowing (−420)) and best/worst tag leaderboards by Δ gap.
- Executive report packet `data/` includes spreadsheet CSV exports (tag/path gap differentials, onboarding, throughput, tag catalog) alongside `packet.cube.json`.
- Findings burndown throughput shows avg MAIN scans per project and observed ScanResult history bounds (newest/oldest).
- Version sprawl packet supports direct/transitive and public/private toggles, plus a per-ecosystem summary table (DependencyMetadata ``direct`` / ``public``).
- Findings burndown reach filter adds PRD and unreachable function/dependency (default ``all`` remains RF+PRF).
- Pyright: `reportImportCycles` and missing-import checks elevated to error; strict roots expanded (`facade/__init__`, `query/__init__`, `operations/__init__`); `reportUnknownVariableType` ratcheted to error for `core/`, `workflows/`, and `operations/`. Dev pins: pyright 1.1.411, ruff 0.15.20, pytest 9.1.1.
- `TabularExport` and CSV helpers moved to `endorlabs.workflows.tabular` (layer-neutral). `endorlabs.workflows.estate.analyze.cardinality.tabular` remains a re-export shim.
- Models aligned to platform OpenAPI / endorctl snapshot 1.7.1080.

### Fixed

- `Query` nested-reference pagination (`estate.collect`, `Finding.list_for_context`, …) no longer treats `next_page_token: 0` as a real cursor; the SDK previously re-requested the same page and duplicated its rows before its loop guard stopped the retry.

### Breaking

- Removed ``InitStatus.openapi_path`` alias; use ``platform_openapi_path``.
- Removed ``session_workspace_dir`` and ``workflow_artifacts_root``; use ``default_runs_dir`` / ``workflow_inventory_root``.
- Removed flat ``.endorlabs-context/openapiv2.swagger.json`` reconcile; OpenAPI lives under ``platform/openapi/`` only.
- `endorlabs.workflows.reports.packet.*` import paths are deprecated one release; use `reports.analyze`, `reports.export`, `reports.bundles`, and `reports.schemas` instead. `endor-reports` entry point is `endorlabs.workflows.reports.cli:main`.

## 0.6.0

Repository history starts from a single clean root; sdists ship package content only (no `tests/`). Prefer **0.6.0+**.

### Added

- Agent skill `endor-workflow-reports`: routes tenant/namespace audit and report requests to script-backed workflow report playbooks without shipping each report as a top-level discovery skill.
- Always-on CI Security Content Guards and expanded pre-commit portable-examples / content checks (emails, non-Endor URLs, estate `-n` literals). Shipped `src/endorlabs` requires placeholder-only `-n` / `--namespace` / `--tenant` values.

### Changed
- Product user-docs scrape removed: prefer Docs MCP (`https://docs.endorlabs.com/mcp`; unsupported harnesses: `https://docs.endorlabs.com/llms.txt`). Removed `include_user_docs` / `--sync-user-docs` / `sync_user_docs()`, the `[docs]` extra, and `InitStatus` user-docs fields.
- Marked `REMOVE_BY_0_7_0` on remaining 0.6.x compat: `InitStatus.openapi_path` alias, flat-OpenAPI reconcile, `session_workspace_dir`, and `workflow_artifacts_root`.
- Hatch sdist target uses `only-packages = true` (aligned with the wheel: `src/endorlabs` only). Historical note: some 0.5.x sdists could include `tests/`; those dirty artifacts were removed from PyPI.
- Portable-examples and fixture scrubbing: customer estate paths and personal emails replaced with placeholders across skills, docs, and unit tests.

### Fixed

### Breaking

## 0.5.4

Supersedes **0.5.2** and **0.5.3** (those releases are withdrawn). Prefer **0.5.4+** and the **wheel** (`pip install endorlabs` / `uv add endorlabs`), not an sdist / `--no-binary` build.

Auth hardening, Query collect pagination, credential/AuthorizationPolicy audit skills, plus the 0.5.2–0.5.3 transport/OAuth fixes below.

### Added

- Agent skill `endor-audit-authorization-policies`: AuthorizationPolicy form audit (comma-separated namespace blobs, IdP claim shape) with heuristic script and shared `endorlabs.workflows.auth.authorization_policy` / `authorization_policy_form` helpers.
- Agent skill `endor-auth-credential-expiry`: tenant APIKey expiration audit with CSV report and workflow helpers in `endorlabs.workflows.auth.credential_expiry`.
- `parse_query_root_count()` — read integer totals from root count-only `Query.create` responses (`count_response` wire shape).
- `reference_next_page_cursor()` / `wire_spec_with_reference_page_cursor()` — nested reference list pagination helpers for custom Query joins.

### Changed
- Auth env parity: removed `ENDOR_AUTH_TENANT` / `ENDOR_INIT_AUTH_TENANT` reads from `Client`; no new auth env vars. Bearer refresh hints are learned in-memory from `GET /v1/auth` (not from namespace), but bearer sessions no longer reauthenticate mid-run. `Client` never writes `ENDOR_TOKEN` or mutates `os.environ`; bearer expiry/401 now fail closed with refresh guidance, while API-key auth retains transport-level reauthentication. Proactive expiry prints a one-time stderr warning (no secrets). `endor-auth check --json` adds `auth_mode_resolved`, `sso_tenant_resolved`, `browser_auth_method_resolved`. Disk persistence remains `endor-auth refresh` only.
- Browser OAuth: live-verified interactive methods are `sso` (explicit tenant required; no silent `endor-admin`), `google`, `github`, `gitlab`, and `email` (requires `--email`). `azureadv2` and `browser-auth` remain experimental. Bare `Client()` without credentials does not open a browser. Only SSO hard-requires `-n` at refresh; social/email tenant access comes from AuthorizationPolicy grants on the resulting token.
- Browser OAuth UX: localhost callback success page and `endor-auth refresh` stdout show whoami identity + token TTL (never the bearer). Shared helpers: `identity_from_auth_payload`, `format_ttl_label` / `expiration_from_auth_payload` in `bearer_token`. Refresh-hint mapping covers `authentication_source=endor` → `email` and IdP object ids → `sso`.
- Browser OAuth (`get_token` / `endor-auth refresh`): accept Endor CLI redirects that return `token` without echoing CSRF `state`, and keep the localhost callback open until timeout so stale tabs cannot abort capture.
- Browser OAuth: bind callback ports in the 30000–30009 range, validate CSRF `state` on redirect, and URL-encode email query parameters.
- Query docs: correct `list_parameters` support matrix; nested join mask and `count_dm` vs `list_groups` traps. Guide: [guides/query-recipes.md](guides/query-recipes.md).
- Write `.env` bearer tokens with owner-only file permissions (`0o600`) during auth refresh workflows.
- Structural transport fixes: per-attempt header build from live session state (401 reauth retries send refreshed bearer token), `threading.RLock` on token refresh, localized HTTP 429 `Retry-After` sleep (delta or HTTP-date, capped at 60s).
- Network retries: `ConnectError` always retried; `TimeoutException` / other `RequestError` retried only for idempotent methods unless `retry_non_idempotent=True` or `ENDOR_RETRY_NON_IDEMPOTENT=1`. Documented in [contracts.md](contracts.md#concurrency-and-transport-retries).
- Stop setting `ENDOR_API` in the process environment from `APIClient` construction; read the default locally instead.
- Cap call graph zstd decompression at 256 MiB to guard against decompression bombs from workspace artifacts.
- Skip integration CI on fork pull requests when repository secrets are unavailable (avoids false-red CI for external contributors).
- EPSS-weighted risk scoring uses a visible missing-data prior (`0.05`; population median ~0.004) with `findings_unscored` on ranked output instead of treating absent EPSS as maximum exploitability.
- Validate `F()` field paths and `date()` / `now()` arguments; add `F.literal()` for explicit enum constants (`F.enum()` remains as deprecated alias). Generated enum frozenset validation deferred to 0.6.
- Shipped agent-knowledge link policy: relative links must stay under the wheel bundle; sync rewrites repo-only `docs/` / `AGENTS.md` paths to GitHub blob URLs.
- Local collect-strategy benchmark spike is not shipped in the wheel.
- Remove no-op `max_workers` / `page_size` parameters from `collect_estate_findings`; guard `get_all` against repeated pagination cursors.

### Fixed

- `client.Query.Project.collect_estate_findings` / `collect_prf_findings` now paginate nested reference lists via `meta.references[ref].list.response.next_page_token` on follow-up `Query.create` calls (previously returned only the first ~100 rows per project). Optional `max_reference_pages` caps continuation depth (parallel to `max_root_pages` on the root Project list).

### Breaking

- Removed non-functional Query `group_by_time` builders (`QuerySpec.group_by_time`, `Reference.group_by_time`, `group_by_time_query_wire`). Time-bucket aggregation: `client.<LogKind>.list_groups(..., list_params=ListParameters(group_by_time=True))` or `endorlabs.workflows.logs.group_by_time.group_by_time_counts`.

## 0.5.1

Auth workflows, workspace layout, and maintainer tooling. Generated models pinned to **endorctl `v1.7.1045`**.

### Added

- Agent skill `endor-auth-setup`, console script `endor-auth` (`check` / `refresh`), and `endorlabs.workflows.auth` session helpers — probe env keys, verify `Client().whoami()`, optional endorctl detection, interactive browser token refresh into `.env`.
- Agent skill `endor-auth-login-count` and `endorlabs.workflows.auth` — AuthenticationLog login-activity CSV via tenant list-path `list_groups` on `spec.claims` with interactive URI filter.

### Changed

- Replaced maintainer-only `devtools/refresh_token_to_dotenv.py` with shipped `endor-auth refresh` and `refresh_token_to_dotenv`.
- Workflow default outputs migrated to three-bucket workspace layout: `workspace/projects/`, `workspace/runs/<run-bucket>/`, `workspace/inventory/` (legacy `workspace/sessions/` and `workspace/artifacts/` deprecated).
- Agent-knowledge e2e tests split: `tests/unit/platform/context/test_agent_knowledge_init_e2e.py` (init, no API) and `tests/integration/workflows/test_retrieve_scan_results_skill.py` (live API); integration test taxonomy and credential gating refined.
- CODEOWNERS default review owner → `@endorlabs/solutions` (Customer Solutions).
- Version cardinality CLI default output → `workspace/runs/version-cardinality/`; `verify_auth` next-steps use `endor-auth refresh --method sso`.
- Pre-commit: block staged `.env` / `.endorlabs-context/`; stderr **Unreleased** changelog reminder on user-facing diffs; shared helpers in `devtools/precommit/git_staged.py` and `endorlabs.utils.repo_paths` (rule `endor-maintainer-tooling`).
- Pyright: drive workflow/operations unknown-type warnings to zero via `workflows.wire_access` helpers, import-cycle breaks, and typed wire-dict narrowing (no user-visible API change).
- Models aligned to platform OpenAPI snapshot (endorctl v1.7.1045).

### Breaking

## 0.5.0

Query module, canonical filters, estate Query migration, and agent-knowledge expansion. Generated models pinned to **endorctl `v1.7.1037`**.

### Added

- **`client.Query` / `client.Query.Project`** — generic graph joins (`execute`, `at_namespace`, `create`) and project-scoped recipes (`count_pv`, `count_dm`, `count_findings_by_category`, `count_findings_by_severity`, `collect_estate_findings`, `discover`, `validate_sample`).
- **`endorlabs.query`** — `QuerySpec`, `QueryExecutor`, `QueryScope`, `TopologySnapshot`, `discover_topology`, `preflight_count`, routing/validation helpers. Guide: [docs/guides/query-recipes.md](guides/query-recipes.md). Contract: `query-vs-list-semantics`. Skill: `endor-route-estate-queries`.
- **`endorlabs.filters`** — canonical main-context, finding category/severity, and project-scope MQL fragments.
- **`endorlabs.tools.list_bounds.count_for_progress`** — shared facade count helper for progress denominators.
- **`endorlabs.workflows.estate.online`** — Query-backed dashboard tiles (`fetch_online_dashboard_counts`).
- **`bootstrap_topology`** estate session helper; **`parallel_over`** scope parallelism.
- **Agent rule `endor-output-shape-routing`** — classify `OutputShape` before estate-scale list or pull.
- **Agent skill `endor-route-estate-queries`** — route estate-scale counts between Query joins and facade list/shard patterns.
- **`ProjectFacade.is_app` / `is_cli` / `is_sbom`** — project registration inventory helpers.
- **`finding_log_trends.build_finding_log_new_vs_resolved_analysis`** and **`workflows/logs/group_by_time`** — FindingLog weekly chart aggregation.
- **`workflows/projects.inventory`** — installation lookup for CLI vs app classification.
- **Wheel `AGENTS.md`** and **`python -m endorlabs.examples.agent_bootstrap`** — consumer agent guide and smoke-test ladder.
- **Bootstrap contracts** — `resource-discovery`, `errors-and-auth`, `list-parameters` in `agent_knowledge_bootstrap_paths()`.
- **Shipped reference** — `reference/filter-enum-snippets.md`.
- **Agent skills** — `endor-author-agent-skill`, `endor-cli-vs-cloud-projects`, `endor-duplicate-projects`, `endor-potentially-reachable-analysis`, `endor-chart-new-vs-resolved-findings`, `endor-ci-endorctl-version-audit`.

### Changed

- **`ParentShard` → `ProjectShard`**; **`NamespaceShard` → `NamespaceGeometry`**; estate workflows and dashboard use **`client.Query.Project.*`** and **`topology.project_shards()`** / **`query_scopes()`**.
- Estate collect uses **`discover_topology`** + Query PV preflight in compile graph; manifest `expected_count` on shard preflight.
- **`APIClient` session hardening** — bearer tokens validate via `GET /v1/auth`; proactive API-key refresh; **`Client.whoami()`** returns **`WhoamiResult`** with expiration metadata.
- **`Client()` timeout** — `timeout=None` by default so `ENDOR_REQUEST_TIMEOUT` / `ENDOR_API_TIMEOUT` apply; `create()` aligns `Request-timeout` when `ENDOR_CREATE_TIMEOUT` is set.
- **Route accessor errors** — actionable messages when UUID strings are passed instead of resource objects.
- **`list_by_*` / `list_for_context`** — return **`list[T]`** at the facade; **`to_*`** stitch accessors still return **`RouteResult`**.
- Skill scripts use **`endorlabs.filters`**, SDK `FindingLog.list_groups`, facade `count`/`list_iter`.
- Renamed **`endorlabs.examples.day0`** → **`endorlabs.examples.agent_bootstrap`**.
- Models aligned to platform OpenAPI snapshot (endorctl v1.7.1037).

### Breaking

- Removed **`endorlabs.workflows.findings.filters`** submodule — use **`endorlabs.filters`** or `from endorlabs.workflows.findings import …` (package re-exports).
- Removed **`endorlabs.workflows.estate.filters.main_context`** — use **`endorlabs.filters`** (masks remain under `workflows.estate.filters.masks`).
- Removed **`discover_project_shards`** / **`discover_tenant_project_shards`** — use **`endorlabs.query.discover_topology`** and **`topology.project_shards()`**.
- **`list_by_*` / `list_for_context`** — return **`list[T]`** instead of **`RouteResult`** (use rows directly; no `.values`).

## 0.4.0

Call-graph export/path workflows, vector-store query CLI, and sweep→export breaking rename. Generated models pinned to **endorctl `v1.7.1002`** (OpenAPI spec SHA-256 `663e91e0…33556`).

### Added

- **Call-graph export primitives** — `run_callgraph_export`, `find_call_graph_path`, `resolve_package_version_with_callgraph`, and `resolve_callgraph_export_artifact` under `endorlabs.workflows.callgraph`.
- **CLIs** — `endor-callgraph-path` (live project path search); `endor-callgraph-search` path mode (`--path-from`, `--path-to`, `--max-depth`); `endor-vector-query` (list/probe/query tenant vector stores).

### Changed

- **Pass 3 naming** — `endor-agent-context` uses `--callgraph-export`, output subdir `callgraph_export/`, and manifest key `artifacts.callgraph_export`.
- **Call-graph search** — multi-hop BFS is a first-class library/CLI primitive; skills updated accordingly.

### Breaking

- Removed **`--callgraph-sweep`** CLI flag — use **`--callgraph-export`**.
- Removed **`run_callgraph_sweep`** and **`endorlabs.workflows.callgraph.sweep`** — use **`run_callgraph_export`**.
- Removed **`artifacts.callgraph_sweep`**, **`callgraph_sweep/`**, and **`callgraph_sweep_manifest.json`** — use **`artifacts.callgraph_export`**, **`callgraph_export/`**, and **`callgraph_export_manifest.json`**.

## 0.3.0

V1 consumer facade cutover: package split, contract-driven routes, `search_by_*` discovery, generated relationship accessors, and removal of deprecated lookup/resolve/shim surfaces. See **Breaking** below for migration paths.

### Added

- **Scan-plane partition accessors** — `{Kind}.list_for_context(source)` and `context_partition_filter()` list rows sharing `context.type` + `context.id` with a source row (e.g. `ScanResult`). See [facade-helpers.md](guides/facade-helpers.md) and [resource-routes.md](generated-reference/resource-routes.md).
- **Generated accessor helpers** — `Finding.list_by_project`, `Finding.to_dependency_metadata`, `ScanResult.list_by_project`, `PackageVersion.list_by_project` return `RouteResult`; relationship map in [resource-routes.md](generated-reference/resource-routes.md). Regenerate with `devtools/codegen/generate_route_contract.py`.
- **Identity lane** — `Project.search_by_name`, `VectorStore.search_by_name`, `AuthorizationPolicy.search_by_claims`, `Vulnerability.search_by_vuln_alias` (bounded list discovery; forwards `list()` kwargs including `mask` and `filter` / `F()`). Contract: [resource-discovery.md](../agent-knowledge/contracts/resource-discovery.md).
- **Facade package** — `facade/` split (`base`, `runtime`, `route_host`, `specialized`, `search`) replacing monolithic `facade.py`.
- **Facade list helpers** — `count()`, `list_groups()`, `latest()` / `latest_created()` / `latest_updated()`, `parent()` on listable facades; catalog in [facade-helpers.md](guides/facade-helpers.md).
- **Facade sugar** — `CallGraphData.decode()` / `fetch()`, `ScanResult.get_logs()`, `ScanResult.latest_created(parent=…)`.

### Changed

- **Discovery** — use `search_by_*` + explicit disambiguation or `get(uuid)` instead of `lookup()` / `Project.resolve()`. See [facade-helpers.md](guides/facade-helpers.md) and `resource-discovery` contract.
- Troubleshooting scan workflows use `ScanResult.list_by_project` and `Project.search_by_name` instead of hand-built filters / `workflows.projects.resolve`.
- Architecture doc: consumer vs generated model planes ([architecture.md](contributing/architecture.md)); removed per-resource schema drift validators; `PolicySpec.finding` / `.notification` use typed config models.
- Estate grouped counts and collect preflight use `facade.count()` / `DependencyMetadata.list_groups()` instead of workflow-local pagination helpers.
- Troubleshooting scan workflows and dependency metadata fetch use `Client` facades instead of raw `APIClient.get` / `get_all` loops.
- CallGraphData wire/decode moved from `operations/call_graph.py` to `resources/call_graph_data.py`; protobuf decoder to `resources/call_graph_data_proto.py`.

### Breaking

- Removed **`Finding.list_by_scan`** — use **`Finding.list_for_context(scan)`** or `list_by_project` + `context_partition_filter(scan.context)`; no shim.
- Removed **`ListableFacade.lookup()`** — use `search_by_*` (discovery) or `get(uuid)`; no shim.
- Removed **`Project.resolve()`** — use `Project.search_by_name`, `get(uuid)`, or `workflows.projects.discovery.resolve_project_candidate`.
- Removed **`workflows.projects.resolve`** (`search_projects_by_name_or_uuid`) — use `client.Project.search_by_name`.
- Removed **`Finding.to_semgrep_rule`** — no workflow or skill consumer; use explicit `Finding.list` / `SemgrepRule.get` when needed.
- Removed **`Finding.list_for_scan`** and **`ScanResult.list_for_project`** — use **`list_for_context`** / **`list_by_project`** (`RouteResult`).
- Removed **`list_scan_results_for_project`** and **`list_projects`** from `workflows.troubleshooting_scans` — use `client.ScanResult.list_by_project` and `client.Project.search_by_name`.
- Removed **`operations.call_graph`** — use **`resources.call_graph_data`** and `client.CallGraphData.decode` / `fetch`.
- Removed **`workflows.callgraph.proto_decode`** — use **`resources.call_graph_data_proto`**.
- **`retrieve_dep_metadata_full`** now takes **`endorlabs.Client`** (first argument), not `APIClient`.
- **`process_project`** (agent context hydration) no longer accepts `api_client`.
- **`run_callgraph_sweep`** no longer accepts `_api_client`.
- Removed **`endorlabs.utils.api_pagination`** (`paginate_raw`, `extract_objects`) — use `facade.list()` / `api_client.get_all` or `operations.list_response.extract_list_objects`.
- Removed **`list_resource_count`** from `workflows.estate.collect.bounds` — use `facade.count()` or `count_for_progress`.
- Removed **`retrieve_call_graph_full`** / **`retrieve_call_graph_for_client`** from `workflows.callgraph.fetch` — use `client.CallGraphData.decode` / `fetch`.
- Removed **`client.ScanLogs`** — use `client.ScanResult.get_logs`.
- Removed **`workflows.estate.collect.shards`** — use **`endorlabs.tools.list_sharding`**.
- Removed **`endorlabs.utils.tabular`** re-exports — use **`workflows.estate.analyze.cardinality.tabular`**.
- Removed **`workflows.projects.resolve.resolve_project`** and **`troubleshooting_scans.resolve_project`** re-export — use **`client.Project.search_by_name`** ([facade-helpers.md](guides/facade-helpers.md)).
- Removed **`endorlabs.tools.dependency_explorer`** — use `workflows.agent_context.hydration`, `workflows.dependencies.*`, `workflows.callgraph.*`, and `client.CallGraphData`.
- Removed **`endorlabs.models`** — use **`endorlabs.resources.base`** (and `resources.finding_config`, `resources.notification_config`, `resources.exception_config`, `resources.field_aliases`).
- Removed **`SchemaDriftDetector`** from **`endorlabs.utils`** — opt-in wire probes: `endorlabs.utils.schema_drift.log_unknown_wire_keys` (not in `__all__`).

## 0.2.0

First release candidate validated via TestPyPI; consolidates estate workflow unification and release automation gates.

### Added

- **`devtools/ship/verify_ship_artifacts.py`** — canonical CI/release gate: upstream OpenAPI SHA verify, model-sync regen, committed-artifact `git diff`, and agent-knowledge `--verify`.
- **`.github/actions/release-build-gate`** — shared quality + ship-artifact + wheel build for production and TestPyPI releases.
- **`endorlabs.tools.list_sharding`** — `ParentShard`, `parallel_map_shards`, and `list_for_shards` for per-project parallel SDK lists.

### Changed

- **`init(sync_skills="claude")`** — generates repo-root `CLAUDE.md` (bootstrap rules + skill index) and `.claude/commands/` slash commands instead of mirroring `.claude/skills/`.
- **Release and TestPyPI workflows** — full ship-artifact verification before publish; optional `--verify-changelog` on release cuts.
- **CI lint** — uses `verify_ship_artifacts.py` instead of separate upstream-only and non-blocking reference-doc drift steps.
- **Model-sync parity** — `validate_contract_artifacts` fails when registry resources lack canonical OpenAPI mapping.
- **Project-scoped empty lists** — `UserWarning` when `Finding`, `ScanResult`, `PackageVersion`, or `DependencyMetadata` return no rows at the client default namespace without `traverse=True`.
- `sast_rule_manager.py` `--name-filter` uses `meta.name matches` (regex) instead of `contains` for substring rule names.
- **CI Endor security scans** — GitHub Action steps use `enable_pr_comments: true` for platform-managed PR review comments (tenant `PRCommentConfig`). Comprehensive SAST uses `--quick-scan`.

### Breaking

- **Estate workflows** — unified `endor-estate` CLI and workspace layout (replaces removed analytics/compile console scripts). Current usage: [estate/README.md](estate/README.md).

  **Removed console scripts / subcommands**

  | Removed | Replacement |
  |---------|-------------|
  | `endor-analytics-export-deps` | `endor-estate pull` + `endor-estate analyze` |
  | `endor-analytics-risk-cardinality` | `endor-estate analyze` (risk step) |
  | `endor-analytics-risk-family-chart` | `viz/estate_dashboard.html` (risk tab) |
  | `endor-compile-dependency-graph` | `endor-estate analyze` (graph step) |
  | `endor-graph-summarize` | `endor-estate summarize` |
  | `endor-estate plan` | `data/collect_manifest.json` |
  | `endor-estate export` | `endor-estate analyze` (viz step) |

  **Layout**

  | Old | New |
  |-----|-----|
  | `.endorlabs-context/session/<slug>/` | `.endorlabs-context/workspace/<slug>-<YYYYMMDD>/` |
  | `layers/dependency_corpus.jsonl` | `data/dependency_metadata.jsonl` |
  | `layers/findings_sca_vulnerability_main.jsonl` | `data/finding.jsonl` |
  | `layers/publisher_index.jsonl` | `data/package_version.jsonl` |
  | `layers/projects.jsonl` | `data/project.jsonl` |
  | `estate_manifest.json` | `data/collect_manifest.json` |
  | `analyses/*` | `intermediate-representation/*` + `viz/estate_dashboard.html` |

  **Python API**

  - `pull_layers` → `collect_workspace`
  - `session_dir_for` → removed (use `workspace_dir_for`)
  - `load_corpus_records` → `load_dependency_metadata_records`
  - `endorlabs.workflows.estate.session.*` → `endorlabs.workflows.estate.workspace.*`

  **Example**

  Before:

  ```bash
  uv run endor-estate pull --namespace tenant.example.child --layers dependency_corpus,findings_sca_vulnerability_main
  uv run endor-estate analyze risk-cardinality --namespace tenant.example.child
  uv run endor-estate export family-risk-chart --namespace tenant.example.child
  ```

  After:

  ```bash
  uv run endor-estate pull --namespace tenant.example.child
  uv run endor-estate analyze --namespace tenant.example.child --workspace .endorlabs-context/workspace/tenant_example_child-20260608
  ```

  Open `.endorlabs-context/workspace/tenant_example_child-20260608/viz/estate_dashboard.html`.

  **IR artifact renames** — re-run `endor-estate analyze --only graph,viz` after upgrading; old filenames and JSON keys are not read.

  | Old IR file | New IR file |
  |-------------|-------------|
  | `leiden_input.json` | `clustering_graph.json` |
  | `graph_partition.json` | `community_detection.json` |
  | `community_summary.json` | `community_profiles.json` |
  | `publisher_rankings.json` | `producer_rankings.json` |

  | Old schema ID | New schema ID |
  |---------------|---------------|
  | `endor.leiden_input.v1` | `endor.clustering_graph.v1` |
  | `endor.graph_partition.v1` | `endor.community_detection.v1` |
  | `endor.community_summary.v1` | `endor.community_profiles.v1` |
  | `endor.publisher_rankings.v1` | `endor.producer_rankings.v1` |

  Selected compile-graph JSON field renames: `source_id`/`target_id` → `importer_vertex_id`/`producer_vertex_id`; `anchor_package_name` → `linking_package_name`; `consumer_row_count` → `import_evidence_count`; `publishers_with_consumers` → `producers_with_importers`; `inbound_edge_count` → `inbound_import_count`. CLI: `partition_graph` → `detect_communities`; `--partition-*` → `--community-*`.

## 0.1.0

First public pre-release on TestPyPI.

### Added

- **Agent knowledge layout (`agent-knowledge/`)** — authoring root with `rules/` (harness bootstrap), `contracts/` (reference), and `skills/` (task playbooks). Shipped wheel mirrors `agent_knowledge/{rules,contracts,skills}/`.
- **`MANIFEST.json` schema v2** — `rules[]`, `bootstrap.rule_ids`; reference-only `contracts[]`.
- **`agent_knowledge_rule_ids()`** — replaces `agent_bootstrap_contract_ids()`; paths resolve from `rules/`.
- **`rule.schema.json`** — validation for bootstrap rule frontmatter (`id`, `tags`, `summary`).
- **Cursor rule provenance** — generated `.mdc` files include `x-endor-generated`, `x-endor-source`, `x-endor-source-sha256`.
- **Shipped agent bundle** — `src/endorlabs/agent_knowledge/` (skills, contracts, workflow index) materialized to `.endorlabs-context/sdk/` on every `endorlabs.init()`; helpers `agent_knowledge_dir()`, `agent_knowledge_index_path()`, `agent_knowledge_manifest()`.
- **`context.json` init manifest** — written under `.endorlabs-context/` with sdk/platform paths and bootstrap flags.
- **`agent-knowledge/skills/` authorship region** — renamed from `skills-src/`; `schema/` (JSON schemas + authoring guide), `workflows.yaml`, contract frontmatter, and `endorlabs.catalog` skill extension metadata.
- **`devtools/codegen/agent_knowledge_catalog.py`** — schema validation, portable `SKILL.md` normalization, workflow catalog merge, pyproject CLI cross-check.
- **`devtools/codegen/sync_agent_knowledge.py`** — sync `agent-knowledge/skills/` into the wheel bundle; CI/pre-push `--verify` drift gate (skills, contracts, INDEX, workflows, MANIFEST).
- **Agent bundle integration e2e** — `tests/integration/platform/context/test_agent_knowledge_e2e.py` validates init materialization and retrieve-scan-results workflow against tenant data.

### Breaking

- **Naming coherence** — authoring `agent-knowledge/` (kebab); shipped module `endorlabs.agent_knowledge` (snake); sync `devtools/codegen/sync_agent_knowledge.py`. Public API: `agent_knowledge_dir()`, `agent_knowledge_manifest()`, `agent_knowledge_rule_ids()`, `agent_knowledge_bootstrap_paths()`; `InitStatus.agent_knowledge_path`; `init(include_agent_knowledge=...)`. Removed `agent_bundle_*` / `include_sdk_bundle` names (no shims).
- **Authoring root** — `agent-skills/` → `agent-knowledge/`; skill directories under `agent-knowledge/skills/`.
- **Bootstrap content** — moved from `contracts/` to `rules/` in authoring and shipped bundle.
- **Manifest** — `schema_version` 2; `bootstrap.contract_ids` → `bootstrap.rule_ids`; bootstrap rows removed from `contracts[]`.
- **Public API** — `agent_bootstrap_contract_ids()` removed; use `agent_knowledge_rule_ids()`.

### Changed

- **Model-sync pipeline** — in-memory staging (dicts + in-process `datamodel_code_generator`); removed committed `workspace/model-sync/` tree; disk writes limited to ship surface (`src/endorlabs/generated/`, stub, reference docs). Path safety via `find_repo_root()` + `safe_repo_output_path()`; removed `--output-root` and `--spec-path` from maintainer CLI.
- **Model-sync maintainer tooling** — removed git-baseline PR delta helpers (`model_sync_pr_deltas.py`, `--delta-summary`); SHA verify (`--verify-upstream-only`), deterministic regen, and CI/pre-push drift gates unchanged.
- **`.endorlabs-context/` layout** — `platform/openapi/`, `sdk/`, `workspace/` (flat root OpenAPI paths are not supported).
- **`InitStatus`** — adds `agent_knowledge_path`, `context_json_path`, and `platform_openapi_path`; `openapi_path` remains as an alias.
- **`sync_skills`** — mirrors from materialized `sdk/skills/`, not repo `agent-knowledge/skills/` (pip-safe).
- **Workflow default outputs** — project artifacts under `.endorlabs-context/workspace/projects/`; troubleshooting session root under `workspace/sessions/troubleshooting/`.
- **Skills and OpenAPI paths** — canonical local OpenAPI path under `.endorlabs-context/platform/`; shipped bundle INDEX documents SDK-only vs bootstrap modes.
- **Shipped `SKILL.md` frontmatter** — portable subset only (`name`, `description`, optional `disable-model-invocation`); `endorlabs.catalog` stripped at sync.
