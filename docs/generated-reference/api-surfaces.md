# API Surfaces (generated)

Auto-generated inventories for stable/public surfaces.

## Model-sync coverage snapshot

- facade contract resources: `59`
- canonical entities (union): `59`

Normative usage: [facade-helpers.md](../guides/facade-helpers.md).

## Top-level exports (`endorlabs.__all__`)

- `AGENT_RULE_EXCEPTION_TYPES`
- `APIClient`
- `AmbiguousError`
- `ApiKeyCredentials`
- `BearerCredentials`
- `Client`
- `ClientIdentity`
- `ConflictError`
- `DeadlineExceededError`
- `EndorAPIError`
- `EndorRuleError`
- `F`
- `FacadeDescription`
- `FilterExpression`
- `ListParameters`
- `ListQueryPerformanceError`
- `LocalContextError`
- `MethodNotSupportedError`
- `NamespaceScopingError`
- `NetworkError`
- `NotFoundError`
- `OutputShapeRoutingError`
- `PageCursor`
- `PermissionDeniedError`
- `PortableExamplesError`
- `RateLimitError`
- `RequestCancelledError`
- `ResourcePage`
- `RouteNotApplicableError`
- `ScanDependencyReceipt`
- `SdkDiscovery`
- `ServerError`
- `UnauthorizedError`
- `ValidationError`
- `WhoamiResult`
- `WorkflowCompositionError`
- `WorkspaceLayoutError`
- `agent_knowledge_bootstrap_paths`
- `agent_knowledge_dir`
- `agent_knowledge_index_path`
- `agent_knowledge_manifest`
- `agent_knowledge_rule_ids`
- `dependency_metadata`
- `describe_resource`
- `discover`
- `finding`
- `init`
- `installation`
- `linter_result`
- `malware`
- `map_status_code_to_exception`
- `metric`
- `namespace`
- `package_version`
- `policy`
- `project`
- `read_scan_dependency_receipt`
- `repository`
- `repository_version`
- `sync_agent_skills`
- `vulnerability`

## Resource modules (`endorlabs.resources.__all__`)

- `api_key`
- `audit_log`
- `authentication_log`
- `authorization_policy`
- `call_graph_data`
- `call_graph_data_proto`
- `code_owners`
- `dependency_metadata`
- `endor_license`
- `finding`
- `finding_log`
- `installation`
- `invitation`
- `linter_result`
- `malware`
- `malware_exposure`
- `malware_exposure_query`
- `metric`
- `namespace`
- `notification_target`
- `package_license`
- `package_version`
- `policy`
- `policy_template`
- `pr_comment_config`
- `project`
- `query_malware`
- `query_vulnerability`
- `repository`
- `repository_version`
- `scan_log_request`
- `scan_profile`
- `scan_result`
- `scan_workflow`
- `scan_workflow_result`
- `semgrep_rule`
- `version_upgrade`
- `vulnerability`

## Facade method signatures

### Compact facade view

| Method | Primary purpose | Key parameters |
|--------|------------------|----------------|
| `list` | List resources with paging/filtering; non-empty `mask` → `dict` rows | `traverse`, `namespace`, `list_params`, `filter`, `mask`, `max_pages` |
| `list_iter` | Stream list results; non-empty `mask` → dict items | same as `list`, iterator output |
| `get` | Fetch one resource by id or resource object | `id_or_resource`, `namespace` |
| `create` | Create resource from payload or builder kwargs | `payload`, `name`, `description`, `namespace_uuid`, `namespace`, `**kwargs` |
| `update` | Patch resource with `update_mask` or field kwargs | `id_or_resource`, `payload`, `update_mask`, `meta_description`, `meta_tags` |
| `delete` | Delete resource by id or object | `name_or_resource`, `namespace`, `ignore_missing` |
| `tag` / `untag` | Tag management on resources supporting tags | `id_or_resource`, `tags`/`keys`, `namespace` |

### `_ListableFacade` methods

- `list(self, traverse: 'bool' = False, concurrent: 'bool' = True, max_workers: 'int' = 10, namespace: 'str | None' = None, list_params: 'ListParameters | None' = None, max_pages: 'int | None' = None, parent: 'Any' = None, filter: 'str | FilterExpression | None' = None, mask: 'str | None' = None, page_size: 'int | None' = None, page_token: 'str | None' = None, page_id: 'str | None' = None, sort_by: 'str | None' = None, desc: 'bool | None' = None, count: 'bool | None' = None, from_date: 'str | None' = None, to_date: 'str | None' = None, archive: 'bool | None' = None, pr_uuid: 'str | None' = None, ci_run_uuid: 'str | None' = None, **kwargs: 'Any') -> 'list[T] | list[dict[str, Any]]'`
- `list_iter(self, traverse: 'bool' = False, concurrent: 'bool' = False, namespace: 'str | None' = None, list_params: 'ListParameters | None' = None, max_pages: 'int | None' = None, parent: 'Any' = None, filter: 'str | FilterExpression | None' = None, mask: 'str | None' = None, page_size: 'int | None' = None, page_token: 'str | None' = None, page_id: 'str | None' = None, sort_by: 'str | None' = None, desc: 'bool | None' = None, count: 'bool | None' = None, from_date: 'str | None' = None, to_date: 'str | None' = None, archive: 'bool | None' = None, pr_uuid: 'str | None' = None, ci_run_uuid: 'str | None' = None, **kwargs: 'Any') -> 'Iterator[T | dict[str, Any]]'`

### `ResourceRuntimeFacade` methods (`ResourceFacade` alias)

- `get(self, id_or_resource: 'str | T', namespace: 'str | None' = None) -> 'T'`
- `create(self, payload: 'Any' = None, *, name: 'str | None' = None, description: 'str | None' = None, namespace_uuid: 'str | None' = None, namespace: 'str | None' = None, **kwargs: 'Any') -> 'T'`
- `update(self, id_or_resource: 'str | T', payload: 'Any | None' = None, *, update_mask: 'str | None' = None, meta_description: 'str | None' = None, meta_tags: 'list[str] | None' = None, namespace: 'str | None' = None, **kwargs: 'Any') -> 'T'`
- `delete(self, name_or_resource: 'str | T', namespace: 'str | None' = None, *, ignore_missing: 'bool' = False) -> 'bool'`
- `tag(self, id_or_resource: 'str | T', tags: 'list[str]', namespace: 'str | None' = None) -> 'T'`
- `untag(self, id_or_resource: 'str | T', keys: 'list[str]', namespace: 'str | None' = None) -> 'T'`

## Client resources (registry-driven)

| Attr | Resource path | Scope | Parent kind | Supported ops |
|------|---------------|-------|-------------|---------------|
| AISastCustomerContext | ai-sast-customer-contexts | tenant | — | list, get, create, update, delete |
| APIKey | api-keys | tenant | — | list, get, create, delete |
| AgentHookEvent | agent-hook-events | tenant | — | list, get |
| AgentHookPolicyDefinition | agent-hook-policy-definitions | tenant | — | list, get, create, update, delete |
| AgentHookSettings | agent-hook-settings | tenant | — | list, get, create, update, delete |
| ArtifactSignature | artifact-signatures | tenant | — | list, get |
| AsyncJob | async-jobs | tenant | — | get, create |
| AuditLog | audit-logs | tenant | — | list, get |
| AuthenticationLog | authentication-logs | tenant | — | list, get |
| AuthorizationPolicy | authorization-policies | tenant | — | list, get, create, update, delete |
| CodeOwners | codeowners | tenant | — | list, get, create, update, delete |
| DependencyMetadata | dependency-metadata | tenant | — | list, get, create, delete |
| EndorIgnoreEntry | endor-ignore-entries | tenant | — | list, get, create, update, delete |
| EndorLicense | endor-licenses | tenant | — | list, get |
| Finding | findings | tenant | — | list, get, update, delete |
| FindingLog | finding-logs | tenant | — | list, get |
| HuggingFaceOrganization | hugging-face-organizations | tenant | — | list, get |
| IdentityProvider | identity-providers | tenant | — | list, get |
| ImportedSBOM | sbom-imports | tenant | — | list, get, create, update, delete |
| Installation | installations | tenant | — | list, get, create, update, delete |
| Invitation | invitations | tenant | — | list, get, create, update, delete |
| LinterResult | linter-results | tenant | — | list, get |
| Malware | malware | oss | — | list, get |
| MalwareExposure | malware-exposure | tenant | — | list, get |
| MalwareExposureQuery | queries/malware-exposure | tenant | — | create |
| Metric | metrics | tenant | — | list, get |
| Namespace | namespaces | tenant | — | list, get, create, update, delete |
| NotificationTarget | notification-targets | tenant | — | list, get, create, update, delete |
| PRCommentConfig | pr-comment-configs | tenant | — | list, get, create, update, delete |
| PackageFirewallLog | package-firewall-logs | tenant | — | list, get |
| PackageFirewallPolicy | package-firewall-policies | tenant | — | list, get, create, update, delete |
| PackageLicense | package-licenses | tenant | — | list, get, create, update, delete |
| PackageManager | package-managers | tenant | — | list, get, create, update, delete |
| PackageVersion | package-versions | tenant | — | list, get, update, delete |
| Policy | policies | tenant | — | list, get, create, update, delete |
| PolicyTemplate | policy-templates | tenant | — | list, get |
| Project | projects | tenant | — | list, get, create, update, delete |
| ProvisioningResult | provisioning-results | tenant | — | list, get |
| Query | queries | tenant | — | create |
| QueryMalware | queries/malware | oss | — | create |
| QuerySimilarPackages | queries/similar-packages | tenant | — | create |
| QueryVulnerability | queries/vulnerabilities | oss | — | create |
| Repository | repositories | tenant | — | list, get, update |
| RepositoryVersion | repository-versions | tenant | project | list, get, update |
| SBOMExport | sbom-export | tenant | — | create |
| SavedQuery | saved-queries | tenant | — | list, get |
| ScanLogRequest | scan-log-requests | tenant | — | create |
| ScanProfile | scan-profiles | tenant | — | list, get, create, update, delete |
| ScanResult | scan-results | tenant | project | list, get, update, delete |
| ScanWorkflow | scan-workflows | tenant | — | list, get, delete |
| ScanWorkflowResult | scan-workflow-results | tenant | — | list, get, delete |
| SecretRule | secret-rules | tenant | — | list, get, create, update, delete |
| SemgrepRule | semgrep-rules | tenant | — | list, get, create, update, delete |
| SystemConfig | system-config | tenant | — | list, get, update |
| VEXExport | vex-export | tenant | — | create |
| VectorStore | vector-stores | tenant | — | list, get |
| VectorStoreQuery | queries/vector-stores | tenant | — | create |
| VersionUpgrade | version-upgrades | tenant | — | list, get, delete |
| Vulnerability | vulnerabilities | oss | — | list, get |

## Identity lane (`search_by_*`)

Bounded list discovery; returns `list[T]` (not `RouteResult`).

| Facade | Method | Match |
|--------|--------|-------|
| `Project` | `Project.search_by_name` | Substring on `meta.name`; partial UUID match |
| `VectorStore` | `VectorStore.search_by_name` | Substring on `meta.name` |
| `AuthorizationPolicy` | `AuthorizationPolicy.search_by_claims` | Claims substring match |
| `Vulnerability` | `Vulnerability.search_by_vuln_alias` | Vuln alias substring (OSS scope) |

## Relationship accessors (generated)

From `route_contract.py`. List accessors return `list[T]`; stitch accessors return iterable `RouteResult` — use `.value` / `.first()` / `.exactly_one()` (`.single` is deprecated) and inspect `.warnings`.
Full edge inventory: [resource-routes.md](resource-routes.md).

| Public method | From → To | Edge id | Wire kind | Returns |
|---------------|-----------|---------|-----------|---------|
| `DependencyMetadata.list_for_context` | ScanResult → DependencyMetadata | `scan.dependency_metadata` | `list_by_context_partition` | `list[T]` |
| `Finding.list_by_project` | Project → Finding | `project.findings` | `list_by_uuid_field` | `list[T]` |
| `Finding.list_for_context` | ScanResult → Finding | `scan.findings` | `list_by_context_partition` | `list[T]` |
| `Finding.to_dependency_metadata` | Finding → DependencyMetadata | `finding.dependency_metadata.by_package` | `list_by_attribute` | RouteResult — `.value` (fallback); iterable |
| `FindingLog.list_for_context` | ScanResult → FindingLog | `scan.finding_logs` | `list_by_context_partition` | `list[T]` |
| `LinterResult.list_for_context` | ScanResult → LinterResult | `scan.linter_results` | `list_by_context_partition` | `list[T]` |
| `Metric.list_for_context` | ScanResult → Metric | `scan.metrics` | `list_by_context_partition` | `list[T]` |
| `PackageLicense.list_for_context` | ScanResult → PackageLicense | `scan.package_licenses` | `list_by_context_partition` | `list[T]` |
| `PackageVersion.list_by_project` | Project → PackageVersion | `project.package_versions` | `list_by_uuid_field` | `list[T]` |
| `PackageVersion.list_for_context` | ScanResult → PackageVersion | `scan.package_versions` | `list_by_context_partition` | `list[T]` |
| `RepositoryVersion.list_for_context` | ScanResult → RepositoryVersion | `scan.repository_versions` | `list_by_context_partition` | `list[T]` |
| `ScanResult.list_by_project` | Project → ScanResult | `project.scan_results` | `list_by_parent` | `list[T]` |
| `ScanWorkflowResult.list_for_context` | ScanResult → ScanWorkflowResult | `scan.scan_workflow_results` | `list_by_context_partition` | `list[T]` |
| `VersionUpgrade.list_for_context` | ScanResult → VersionUpgrade | `scan.version_upgrades` | `list_by_context_partition` | `list[T]` |

## Custom and wire facades

| Facade | Method | Purpose |
|--------|--------|---------|
| `CallGraphData` | `decode(package_version, …)` | Decoded call graph JSON for a PackageVersion |
| `CallGraphData` | `fetch(package_version, …)` | Raw CallGraphData wire envelope |
| `AgentTelemetry` | `activity(window_days=…)` | Agents Hub / Agent Kit per-agent usage summary |
| `AgentTelemetry` | `calls(agent_id, …)` | One page of recent Agent Kit API calls |
| `AgentTelemetry` | `iter_calls(agent_id, …)` | Yield Agent Kit call rows across cursor pages |
| `Query` | `create(payload=…, namespace=…)` | POST a graph join (root kind + nested references) |
| `Query` | `execute(spec, scopes, parse=…)` | Run a custom join per QueryScope and merge parsed maps |
| `Query` | `at_namespace(spec, namespace, parse=…, merge=…)` | Paginated join at one wire namespace |
| `Query.Project` | `count_pv(projects, …)` | Main-context PackageVersion counts via graph join |
| `Query.Project` | `count_dm(projects, …)` | DependencyMetadata importer counts per project |
| `Query.Project` | `count_findings_by_category(projects, …)` | Finding category counts (VULN/SECRETS/MALWARE) via graph join |
| `Query.Project` | `collect_estate_findings(projects, …)` | Masked main-context SCA/vulnerability finding rows |
| `Query.Project` | `discover(namespace, …)` | Bounded topology discovery (projects, shards, query scopes) |
| `Query.Project` | `validate_sample(projects, recipe=…)` | Compare Query recipe output to facade count on a sample |
| `ScanResult` | `get_logs(scan_result, …)` | Scan log messages via ScanLogRequest API |

## Universal list helpers (`ListableFacade`)

Available on every listable registry facade unless noted.

| Method | Purpose |
|--------|---------|
| `count(**list_kwargs)` | Server-side row count |
| `list_groups(*, paths, **kwargs)` | Group-by aggregation buckets |
| `latest(sort_by=..., **kwargs)` | Newest single row (`max_pages=1`) |
| `latest_created(**kwargs)` | Sugar for `sort_by="meta.create_time"` |
| `latest_updated(**kwargs)` | Sugar for `sort_by="meta.update_time"` |
| `parent(resource)` | GET parent row via registry `parent_kind` |

`list(count=True)` emits `DeprecationWarning` and delegates to `count()`.
