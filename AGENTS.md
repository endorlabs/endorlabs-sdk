# Endor Labs SDK — contributor agent guide

> **Audience:** Maintainers and agents working **in this repository**.
> - **SDK consumers / installed wheel:** use the shipped guide — `endorlabs.discover()` → `INDEX.md` / wheel `AGENTS.md` (`agent_knowledge_index_path()`). Do **not** treat this file as the consumer entrypoint.
> - **Install / quick start:** [README.md](README.md) · normative behavior [docs/contracts.md](docs/contracts.md).
> - **Human maintainer checklist:** [CONTRIBUTORS.md](CONTRIBUTORS.md) · layout [docs/contributing/repository-layout.md](docs/contributing/repository-layout.md).

This root `AGENTS.md` is **not** bundled in the `endorlabs` PyPI package.

## Start here (contributors)

| You need | Go to |
| -------- | ----- |
| Install and first API calls (any project) | [README.md](README.md) |
| Consumer / agent task index (shipped) | `agent_knowledge_index_path()` → `INDEX.md` |
| Edit models / OpenAPI sync | [docs/contributing/architecture.md](docs/contributing/architecture.md) · skill **endor-implement-sdk-resource** · `devtools/codegen/` |
| Route semantics / accessors | [docs/generated-reference/resource-routes.md](docs/generated-reference/resource-routes.md) · [docs/guides/facade-helpers.md](docs/guides/facade-helpers.md) · `src/endorlabs/operations/routes.py` |
| Author agent skills / rules | [agent-knowledge/](agent-knowledge/) · [agent-knowledge/schema/README.md](agent-knowledge/schema/README.md) · skill **endor-author-agent-skill** |
| Sync shipped wheel mirror | `uv run python devtools/codegen/sync_agent_knowledge.py` (then `--verify`) |
| Commit / open a PR | [CONTRIBUTORS.md](CONTRIBUTORS.md#before-you-commit--open-a-pr) · [.github/pull_request_template.md](.github/pull_request_template.md) |

## Where to edit (and what to run)

| Change | Primary paths | Checks |
| ------ | ------------- | ------ |
| Wire models / registry | `devtools/codegen/model_sync.py`, `src/endorlabs/generated/` | `verify_ship_artifacts`, unit + pyright |
| Facade / routes | `src/endorlabs/facade/`, `src/endorlabs/operations/routes.py` | `tests/unit/hosting/`, `tests/unit/client/` |
| Agent skills / rules / contracts | `agent-knowledge/` → sync → `src/endorlabs/agent_knowledge/` | `sync_agent_knowledge.py --verify`, drift tests |
| Workflows / CLIs | `src/endorlabs/workflows/` | workflow unit tests; note: not semver-stable through v1.0 |
| Public docs / README | `docs/`, `README.md` | changelog Unreleased when user-facing |

## Consuming vs contributing

**Consumers:** `endorlabs.Client(...)` without editing this repo; agent guidance from the **wheel** (`discover()` / `init()`).

**Stability:** Only `Client` / `APIClient` and resource facades are semver-protected. `endorlabs.workflows` is scheduled to leave the core wheel at **v1.0.0**.

## Critical validation traps (maintainer reminder)

Canonical trap text lives in shipped
[critical-validation-traps.md](agent-knowledge/reference/critical-validation-traps.md)
(also Tier-0 [INDEX.md](agent-knowledge/INDEX.md)). Keep examples portable (placeholders only).

<!-- trap-ids: ambiguous-project-url, project-scoped-list-namespace, finding-branch-refs, tenant-wide-scan-cost, list-masks-return-dict, portable-examples, pagination-completeness-capped, route-context-edge-required, scan-dependency-receipt-unavailable -->

- **ambiguous-project-url** — identical `meta.name` may exist under multiple child namespaces; prefer UUID `get()` or exact name in one namespace for writes.
- **project-scoped-list-namespace** — resolve `Project` first; pass `namespace=project.namespace` or `list_by_project`.
- **list-masks-return-dict** — non-empty `mask=` → `dict` rows.
- **route-context-edge-required** — `list_for_context` only on route-contract kinds.

## Bootstrap (repo / wheel)

| Need | Approach |
| ---- | -------- |
| API + workflow CLIs | **SDK-only** — no `.endorlabs/` |
| INDEX / MANIFEST without cwd writes | `agent_knowledge_index_path()`, `agent_knowledge_manifest()` |
| Cwd-relative skills + optional OpenAPI | `endorlabs.init()` or `uv run endor-context` |

After editing `agent-knowledge/`, run sync so `src/endorlabs/agent_knowledge/` matches. Consumer projects should **gitignore** `.endorlabs/`.

## Further reading

| Topic | Location |
| ----- | -------- |
| Architecture | [docs/contributing/architecture.md](docs/contributing/architecture.md) |
| Repository layout | [docs/contributing/repository-layout.md](docs/contributing/repository-layout.md) |
| Contracts | [docs/contracts.md](docs/contracts.md) |
| Skill composition | [agent-knowledge/schema/README.md](agent-knowledge/schema/README.md#skill-composition-and-handoffs) |

Maintainer setup: [CONTRIBUTORS.md](CONTRIBUTORS.md).
