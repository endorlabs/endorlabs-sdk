# SDK examples and skill walkthrough

Learning path for trying the SDK against a real tenant. **Skills are the source of
truth** for full workflows; this guide adds minimal API snippets and points to the
shipped playbooks.

**Prerequisites:** credentials in env (see [README.md](../../README.md#configuration)),
`ENDOR_NAMESPACE` set, and `uv run --env-file .env` when using a local `.env` file.

**Skill locations:**

- Wheel: `endorlabs.agent_knowledge_index_path()` → `skills/<id>/SKILL.md`
- Materialized: `.endorlabs/_cache/sdk/skills/<id>/SKILL.md` after `endorlabs.init()`

## 1. Verify auth and tenant

```python
import endorlabs

client = endorlabs.Client()
print(client.whoami())
```

Environment variables and `.env` layout: [README — Configuration](../../README.md#configuration) and [contracts.md](../contracts.md).

### Browser auth

Interactive browser login is **opt-in**. Documented methods: **`sso`** (requires
`auth_tenant=` / `ENDOR_NAMESPACE`), **`google`**, **`github`**, **`gitlab`**,
and **`email`** (requires `--email` / `auth_email=`). If a valid `ENDOR_TOKEN`
is already set, it is used and no browser opens. Bare `Client()` without
credentials does not open a browser; auth is checked on the first API call
(`whoami`, `list`, …). `client.<Kind>.describe()` works before auth.

```bash
uv run endor-auth refresh --method sso -n <tenant>
# or: --method google | github | gitlab
# or: --method email --email <addr>
# refresh prints whoami + TTL; then run workflows with --env-file
uv run --env-file .env …
```

See skill **endor-auth-setup** and contract `errors-and-auth` (supported methods table).

### SSO / login investigations

Use the **endor-troubleshoot-authlog** skill: [SKILL.md](../../agent-knowledge/skills/endor-troubleshoot-authlog/SKILL.md). Composition and handoffs: [schema/README.md](../../agent-knowledge/schema/README.md#skill-composition-and-handoffs).

## 2. Discovery — namespaces and projects

Minimal list/traverse patterns (expanded in [Quick start](../../README.md#quick-start)):

```python
import os
import endorlabs

client = endorlabs.Client(tenant=os.getenv("ENDOR_NAMESPACE", "tenant.namespace"))

namespaces = client.Namespace.list(traverse=True)
print(f"Namespaces: {len(namespaces)}")

projects = client.Project.search_by_name(
    "github.com/org/repo",
    traverse=True,
    max_pages=2,
)
for project in projects[:5]:
    print(project.meta.name if project.meta else project.uuid)
```

For repo URL discovery, prefer **`Project.search_by_name`** over unfiltered `Project.list(traverse=True)` — see [facade-helpers.md](facade-helpers.md). Tenant-wide namespace inventory still uses `Namespace.list(traverse=True)` (shown above).

**Skill:** [endor-retrieve-scan-results](../../agent-knowledge/skills/endor-retrieve-scan-results/SKILL.md) —
Project → ScanResult → Finding hierarchy, namespace scoping, and filters.

**Guide:** [retrieving-scan-results.md](retrieving-scan-results.md) · **Accessors:** [facade-helpers.md](facade-helpers.md) · [resource-routes.md](../generated-reference/resource-routes.md)

## 3. Filters with `F()`

Resolve a `Project` first, then list in that project's namespace:

```python
from endorlabs import F  # not endorlabs.filters (MQL fragments only)

# namespace + project_uuid are inputs the caller already knows
project_uuid = "00000000-0000-0000-0000-000000000000"
project = client.Project.get(project_uuid)
critical = client.Finding.list_by_project(
    project,
    filter=F("spec.level") == "FINDING_LEVEL_CRITICAL",
    max_pages=1,
)
print(f"Critical findings (first page): {len(critical)}")
```

Use `F().matches(...)` on string fields and `F().contains(...)` on array fields only.
See [contracts/list-parameters.md](../../agent-knowledge/contracts/list-parameters.md).

## 4. Discovery and cross-resource joins

```python
# Discovery by repo URL (bounded list of candidates; disambiguate before any write)
candidates = client.Project.search_by_name(
    "github.com/org/repo",
    traverse=True,
    max_pages=2,
)
for candidate in candidates[:5]:
    print(candidate.meta.name if candidate.meta else candidate.uuid)

# After selecting one project explicitly (UUID get or get_by_name in one namespace)
project_uuid = "00000000-0000-0000-0000-000000000000"
project = client.Project.get(project_uuid)

# Prefer list_by_project — do not filter ScanResult on spec.project_uuid (400)
scan_results = client.ScanResult.list_by_project(
    project,
    sort_by="meta.create_time",
    desc=True,
    max_pages=1,
)
findings = client.Finding.list_by_project(project, max_pages=1)
print(f"Findings in this sample: {len(findings)}")
```

**Skill:** [endor-retrieve-scan-results](../../agent-knowledge/skills/endor-retrieve-scan-results/SKILL.md)

## 5. Field masks (sparse list rows)

```python
rows = client.Project.list(
    mask="meta.name,uuid",
    traverse=True,
    max_pages=1,
    page_size=10,
)
for row in rows:
    assert isinstance(row, dict)
    print(row.get("meta", {}).get("name"), row.get("uuid"))
```

See [consumer-ux-list-update.md](consumer-ux-list-update.md).

## 6. Scan troubleshooting — logs and diffs

When scan results look wrong or regressed, use the troubleshooting workflow (writes
artifacts under `.endorlabs/tasks/<slug>-<YYYY-MM-DD>/troubleshooting/`):

```bash
uv run --env-file .env python -m endorlabs.workflows.troubleshooting_scans.fetch_scan_results \
  --tenant YOUR_TENANT \
  --project-name "https://github.com/org/repo.git" \
  --limit 10
```

**Skill:** [endor-troubleshooting-scans](../../agent-knowledge/skills/endor-troubleshooting-scans/SKILL.md)

## 7. Call graph (optional)

For symbol search and path extraction from decoded call graph artifacts:

```bash
uv run --env-file .env endor-callgraph-search --help
```

For a full project context bundle including call graph export:

```bash
uv run --env-file .env endor-agent-context --help
```

**Skill:** [endor-fetch-and-search-call-graph](../../agent-knowledge/skills/endor-fetch-and-search-call-graph/SKILL.md)

## 8. Agent bootstrap (optional)

SDK API usage does not require local context files. For cwd-relative skills and
offline OpenAPI:

```python
import endorlabs

status = endorlabs.init()  # materializes sdk/ by default
# Full mirror: endorlabs.init(include_openapi=True)
# Product docs: Docs MCP — https://docs.endorlabs.com/introduction/docs-mcp-server
```

```bash
uv run endor-context --sync-openapi
```

See [README — Agent bootstrap](../../README.md#agent-bootstrap-discover-vs-init),
shipped `INDEX.md` via `discover().agents_guide`,
[AGENTS.md — Bootstrap (repo / wheel)](../../AGENTS.md#bootstrap-repo--wheel)
(contributors), and [CONTRIBUTORS.md — Optional: SDK bootstrap and OpenAPI](../../CONTRIBUTORS.md#optional-sdk-bootstrap-and-openapi).

## Suggested order for a first tenant session

| Step | Action | Skill |
| ---- | ------ | ----- |
| 1 | `whoami()` + list projects | retrieve-scan-results |
| 2 | Latest ScanResult + findings for one project | retrieve-scan-results |
| 3 | If scans look wrong | troubleshooting-scans |
| 4 | If reachability/graph questions | fetch-and-search-call-graph |
| 5 | Materialize skills for IDE/agents | `endorlabs.init()` / endor-context |

After **endor-troubleshooting-scans**, use scan UUIDs from the pairs/diff artifacts with
**endor-retrieve-scan-results** (`Finding.list_for_context(scan)`) for finding-level drill-down.
For policy, reachability, or dependency lineage questions, follow the **Related skills**
tables in each skill's `SKILL.md`.

### Tenant executive HTML packet

For a browser handoff covering onboarding growth, scan/PR cadence, version sprawl,
and FindingLog burndown:

```bash
uv run --env-file .env endor-reports build -n <tenant>
# Or: uv run --env-file .env endor-reports -n <tenant>
```

See [executive-report-packet.md](executive-report-packet.md). Agents: skill
**endor-workflow-reports**.


### Custom exception Rego (via shared library)

Portable drop-in: [examples/via-shared-lib-exception/](examples/via-shared-lib-exception/) —
except findings whose leaf is reachable under a shared library using
`graph.reachable` on `PackageVersion.spec.resolved_dependencies.dependency_graph`.
Production automation should call `endorlabs.Client` and workflow modules directly;
skills are playbooks, not runtime dependencies.
