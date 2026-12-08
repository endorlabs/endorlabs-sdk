---
id: endor-list-query-performance
tags: [list, pagination, performance, filter, query]
summary: >-
  Scope and selective filters first; prefer == / in over matches for known
  string values on list, count, list_groups, and Query; do not set page_size
  unless asked.
---

# List query performance

Guidance for SDK `list()` / `list_iter()` / `count()` / `list_groups()`,
**Query** node `list_parameters.filter`, workflow CLIs, and session scripts.

Examples use **placeholders only** (`<tenant>`, `<child-ns>`, `<field>`,
`<value>`, `pypi://<package>`). Never embed real customer namespaces, UUIDs,
or package coordinates in this rule or in copied snippets.

## Scope first

- Prefer **`Client(tenant="<child-or-leaf-namespace>")`** and **list without `traverse`**
  when you only need resources in that namespace.
- Use **`traverse=True`** from the tenant root only when you intentionally need the
  whole hierarchy.

`list(traverse=True)` is **not** one cheap request: the client discovers child
namespaces, then queries each (concurrent by default). Prefer a child
`Client(tenant=…)` without traverse when you only need one namespace. Broad
unfiltered traverse also does not guarantee a fast server-side plan.

### Traverse is not the same on every method

| Method | Typical `traverse=True` behavior |
|--------|----------------------------------|
| `list` | Discover children, then **N** per-namespace queries (`concurrent=True` by default; pass `concurrent=False` for one sequential ExpandTraverse-style request). Hard-fails when the child set exceeds the ExpandTraverse cap (~100). |
| `list_iter` | Sequential only — `concurrent=True` raises `NotImplementedError`. |
| `count` | **One** wire request with server-side hierarchy expansion (namespace regex). Does **not** concurrent-fan-out like `list`. |
| `list_groups` | One wire request for hierarchy expansion, but **group pages can paginate** — budget for multiple pages when buckets are large. |

Do not assume “every facade with `traverse=True` fans out like `list`.”

## String search conventions (any string field)

Applies to **every** string filter path — names, URIs, refs, package coordinates,
claims, messages, labels — on **facade** calls **and** on each **Query** node’s
`list_parameters.filter`.

| Situation | Prefer | Avoid |
|-----------|--------|--------|
| Exact known value(s) (catalog, UUID, full coordinate, fixed enum) | `==` or `in […]` | `matches` |
| Presence / “is any of these packages/libs used?” | One `list_groups` (or `count`) with `field in ["<a>", "<b>", …]` | N× `count` + `matches` |
| Genuine substring / regex / open-ended text | `matches` (accept higher cost) | Using `matches` when the exact string is already known |

**Rules**

1. If the agent (or catalog) already knows the **exact** string(s), emit
   ` <field>=="<value>" ` or ` <field> in ["<v1>", "<v2>", …] ` — never
   ` <field> matches "<value>" ` for that case.
2. Prefer **ecosystem-qualified** identity strings when the field stores them
   (e.g. `pypi://<package>`, `npm://<package>`), not bare substrings.
3. **`matches`** is for open search only. On many deployments it rides a
   heavier text-search path; estate-wide `matches` + `traverse` can be
   **orders of magnitude** slower than equality/`in` for the same hit set.
4. Collapse catalogs into **one** selective filter (`in […]`) and map hits
   client-side — do not loop one `matches`/`count` per token.
5. Same conventions on **`client.Query.create`**: every nested node filter
   follows `==` / `in` over `matches` when values are known.

```text
# Prefer (placeholders)
spec.dependency_data.package_name in ["pypi://<package-a>", "npm://<package-b>"]
meta.name=="<exact-name>"
spec.uri=="<exact-uri>"

# Avoid when the exact value is already known
spec.dependency_data.package_name matches "<package-a>"
meta.name matches "<exact-name>"
```

For presence rollups, prefer **`list_groups`** with `paths=["<group-field>"]`
and an `in` filter over N independent `count(matches=…)` calls.

## Filters (general)

- Prefer **selective filters** that narrow rows before pagination.
- **Filter** selects rows; **mask** trims returned fields — do not conflate them.
- A non-empty **mask** returns **`dict`** rows, not Pydantic models.

## Pagination

- **Do not set `page_size`** unless the user explicitly asks. Rely on API/SDK defaults.
  Very small `page_size` (especially `1`) can be pathologically slow on log-style resources
  (`AuditLog`, `FindingLog`, `AuthenticationLog`, …).
- **`max_pages`** caps client-side fetch depth **per namespace query**. With
  `list(traverse=True, concurrent=True)`, that is still up to N namespace
  requests (each capped). It does not replace selective `filter` or namespace
  scope.
- For log resources, cap **`max_pages` only** and leave `page_size` unset.

## Debugging slow lists / Query

1. Narrow to a **child namespace** without `traverse`.
2. Replace `matches` with `==` / `in` when the value set is known; re-time.
3. Add or tighten **`filter`** when supported (facade and each Query node).
4. Compare with `endorctl api list` (same resource, namespace, filter, traverse).
5. Use a shorter read timeout when iterating locally.

## Query graph joins

- **`endorlabs.query`** (`client.Query.create`) is the platform **graph join** API — root kind + nested references. Supported `list_parameters` per node: `filter`, `mask`, `count`, root `group` (limited), pagination — **not** `group_by_time`. See [query-vs-list-semantics](../contracts/query-vs-list-semantics.md).
- **String filters on Query nodes** use the same `==` / `in` vs `matches` conventions as facade lists (above).
- Shipped **count recipes** POST to each project's **wire namespace** — not tenant root alone. Run `validate_sample()` on a small mix of namespaces before estate-wide count joins.
- **Time buckets / log trends:** facade `list_groups` — not Query.
- **Row export** at estate scale (`endor-estate pull`, JSONL) still uses `list_for_shards` when full pagination/checkpointing is needed.
- Classify **`OutputShape`** before estate-scale lists — see `rules/endor-output-shape-routing.md`.

See also `rules/endor-namespace-scoping.md` and `contracts/list-parameters.md`.
