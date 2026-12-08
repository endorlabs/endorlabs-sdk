# Endor Labs SDK — agent section (consumer project)

Paste this section into an **existing** project `AGENTS.md`, or copy the file as a
standalone root guide when starting fresh.

**Full Tier 0 reference** (task index, trap tables): read `discover().index` —
shipped as `INDEX.md` in the wheel (`endorlabs.agent_knowledge_index_path()`).

## Endor Labs SDK

```python
import endorlabs

# 0. Map (no credentials)
print(endorlabs.discover())
d = endorlabs.discover()
# Open INDEX.md (d.index) and the skill for your task — not every bootstrap path.
client = endorlabs.Client(tenant="your-tenant")
print(client.Finding.describe())  # no credentials required

# 1. Auth
# uv run endor-auth check --tenant your-tenant
print(client.whoami())  # not Namespace.list()

# 2. Workflows — skills not on dir(client)
endorlabs.init(include_openapi=False)
# Read .endorlabs/_cache/sdk/skills/<id>/SKILL.md
```

### Task routing

| Task | Skill / rule |
|------|----------------|
| Project / findings / scans | **endor-retrieve-scan-results** |
| Auth | **endor-auth-setup** |
| AuthLog / SSO | **endor-troubleshoot-authlog** |
| Estate / list cost | rules `endor-list-query-performance`, `endor-namespace-scoping` |

### Auth (`.env`)

One mode only: `ENDOR_TOKEN` + `ENDOR_NAMESPACE`, **or** key + secret + namespace. Not both token and API key (breaks MCP/endorctl).

Probe: `uv run endor-auth check`. Refresh: `uv run endor-auth refresh --method sso -n <tenant>`. Skill: **endor-auth-setup**.

### High-signal traps

See INDEX.md for the full table. Most common:

- `list(filter=F(...), …)` — never positional `F()`
- `from endorlabs import F` — not `from endorlabs.filters import F` (`filters` is MQL fragments only)
- `ScanResult.list_by_project(project)` — not `spec.project_uuid` on ScanResult/FindingLog (`meta.parent_uuid`)
- Project-scoped lists: resolve `Project`, use `namespace=project.namespace` or `list_by_*`
- Prefer `Project.get(uuid)` / exact name lookup over `search_by_name(...)[0]` for writes
- Call graph: `init()` → skill **endor-fetch-and-search-call-graph**; `decode()` not `fetch()` alone

### Outputs

Write artifacts under `.endorlabs/` (gitignore this tree):

- `tasks/<slug>-<YYYY-MM-DD>/projects/` — project bundles and per-uuid reachability JSON
- `tasks/<slug>-<YYYY-MM-DD>/<activity>/` — CSV, JSON, RCA (activity segment per skill; see INDEX)
- `reports/<subcommand>/` — report CSV/HTML outputs
- `tasks/inventory/` — namespace inventories (no tenant-day bucket)

### MCP (optional)

Narrow reads/scans only. Estate traversal and RCA use SDK `Client`, not MCP.
