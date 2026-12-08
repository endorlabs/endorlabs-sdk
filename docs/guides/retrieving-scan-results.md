# Retrieving ScanResult and Findings

Agent skill (on-demand): [endor-retrieve-scan-results](../../agent-knowledge/skills/endor-retrieve-scan-results/SKILL.md). General **`traverse`** patterns: [namespace-traversal.md](../contributing/namespace-traversal.md). List performance: [list-query-performance.md](../contributing/list-query-performance.md).

## Concepts

- **ScanResult**: Scan metadata, environment, runtime stats, policies triggered; `spec.findings` holds Finding UUIDs. Project link is `meta.parent_uuid` — do **not** filter on `spec.project_uuid` (API 400); use `ScanResult.list_by_project`.
- **Finding**: Security findings; linked by `context.type` / `context.id` (scan plane) and `spec.project_uuid`.
- **Relationship**: Project (`meta.name` = repo URL) → ScanResult (`meta.parent_uuid` = Project UUID) → Finding rows (via `list_for_context(scan)`, `list_by_project`, or `spec.findings` UUIDs + `get`).

## Default workflow (one project)

1. **Resolve Project** — prefer `Project.get(uuid)` or exact `Project.get_by_name(name, namespace=…)` in the owning namespace. Use `search_by_name` only for discovery; **never** take `search_by_name(...)[0]` as the target for a write or rescan.
2. **Scan results** — `client.ScanResult.list_by_project(project, limit=1)` (newest-first, `max_pages=1`) or explicit `sort_by="meta.create_time", desc=True, max_pages=1`. For N newest scans use `limit=N`, not `max_pages>1` with sort (platform rejects sorted `page_id` cursors — [list-parameters](../../agent-knowledge/contracts/list-parameters.md)).
3. **Findings** — choose by intent:
   - To identify findings a **specific scan recorded**, use the UUIDs in `scan.spec.findings` when that field is populated, then `Finding.get(uuid)` for the current resource representation (UUID membership alone does not establish historical field values).
   - To list findings in the same **project and scan context**, use `Finding.list_for_context(scan)`. Multiple scan executions can share that context.
   - For project-wide samples, `Finding.list_by_project(project, max_pages=…)`. **Do not** use `traverse=True` here — wrong namespace causes empty rows, not errors ([contracts.md](../contracts.md) — project-scoped lists).

Generated list accessors return **`list[T]`** like `.list()`. Stitch accessors (`to_dependency_metadata`) return **`RouteResult`**. See [facade-helpers.md](facade-helpers.md) and [resource-routes.md](../generated-reference/resource-routes.md).

```python
# namespace + project_uuid are inputs the caller already knows
with Client(tenant=namespace) as client:
    project = client.Project.get(project_uuid)
    findings = client.Finding.list_by_project(project, max_pages=1)
    scans = client.ScanResult.list_by_project(
        project, max_pages=1, sort_by="meta.create_time", desc=True
    )
    if scans:
        scan = scans[0]
        # Context-plane list (may include findings from other executions
        # that share the same context):
        scan_findings = client.Finding.list_for_context(scan, max_pages=1)
```

### Requesting a rescan (explicit project only)

Require an explicitly selected `Project` before any write. Waiting until
`processing_status.scan_state == SCAN_STATE_IDLE` only establishes that the
project is idle again—it does **not** prove which request produced a later
`ScanResult`. Prefer correlating via `scan.spec.findings` / scan metadata after
idle, not “newest scan after wait.”

```python
# project must already be selected (get / get_by_name), not search_by_name()[0]
client.Project.update(project, scan_state="SCAN_STATE_REQUEST_FULL_RESCAN")
client.wait_until(
    lambda: (
        (p := client.Project.get(project))
        and p.processing_status.scan_state == "SCAN_STATE_IDLE"
    ),
    timeout=300,
)
# IDLE ≠ “this wait’s scan”; resolve the intended ScanResult explicitly.
```

Use **field-mask** (`mask=` / `--field-mask`) for smaller responses; with a **non-empty** mask, `list()` returns **dict** rows, not full resource models.

## When to use traverse

| Goal | Traverse? |
|------|-----------|
| Findings or scans for a **resolved project** | **No** — `namespace=project.namespace` or `parent=project` |
| **Discover** Project when namespace unknown | **Yes** — bounded `Project.search_by_name(query, traverse=True, max_pages=…)` (or exact `Project.list(filter='meta.name=="…"', traverse=True, max_pages=1)` when URL is known) |
| **Tenant-wide** finding/report (user explicitly asked) | **Yes** — selective `filter`, cap `max_pages`; see [namespace-traversal.md](../contributing/namespace-traversal.md) |

Do not run unbounded tenant-wide `Finding.list(traverse=True)` during routine single-repo triage.

## Branch multiplicity

Findings are per **RepositoryVersion** (branch). The same issue may appear once per scanned branch. `spec.source_code_version.ref` may be a short name (`main`) or a full ref — verify with `RepositoryVersion.list` or list findings without a branch filter before narrowing.

## Resources

- SDK: `client.Project`, `client.ScanResult`, `client.Finding`
- [contracts.md](../contracts.md) — traverse, mask, project-scoped namespace
- [reference/resources.md](../reference/resources.md)

Runnable patterns: `tests/`; product docs via Docs MCP when configured.
