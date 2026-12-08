# Endor Labs SDK — agent guide (consumer)

> Shipped in the `endorlabs` wheel. Repo-root `AGENTS.md` in the SDK GitHub repo is for **contributors** only.

**Canonical Tier 0:** [`INDEX.md`](INDEX.md) — task index, traps, bootstrap rules. Included in `discover().bootstrap_paths`.

## Quick entry

```python
import endorlabs

d = endorlabs.discover()
# Open INDEX.md (d.index) and the skill for your task — not every bootstrap path.
# print(client.Finding.describe()) works before auth (deferred credential check).
```

Do not grep the SDK source tree as primary discovery. Use wheel paths from `discover()`.

## Task index

| Task | Open first |
|------|------------|
| Project / findings / scan retrieval | [`skills/endor-retrieve-scan-results/SKILL.md`](skills/endor-retrieve-scan-results/SKILL.md) · [INDEX.md](INDEX.md) |
| Auth / credentials | [`skills/endor-auth-setup/SKILL.md`](skills/endor-auth-setup/SKILL.md) |
| AuthLog / SSO login issues | [`skills/endor-troubleshoot-authlog/SKILL.md`](skills/endor-troubleshoot-authlog/SKILL.md) |
| Estate / aggregation / list cost | [`rules/endor-list-query-performance.md`](rules/endor-list-query-performance.md) · [`rules/endor-namespace-scoping.md`](rules/endor-namespace-scoping.md) |
| Scan pipeline RCA | [`skills/endor-troubleshooting-scans/SKILL.md`](skills/endor-troubleshooting-scans/SKILL.md) |
| Full trap tables | [`INDEX.md`](INDEX.md) · [`reference/critical-validation-traps.md`](reference/critical-validation-traps.md) |

## Where to go next

| Need | Location |
|------|----------|
| Traps, auth, client basics, validation | [`INDEX.md`](INDEX.md) |
| Skill playbooks | `MANIFEST.json` → `skills/<id>/SKILL.md` (materialize: `endorlabs.init()`) |
| Call graph workflow | `skills/endor-fetch-and-search-call-graph/SKILL.md` after `init()` |
| Paste into an existing project `AGENTS.md` | [`templates/consumer-AGENTS.md`](templates/consumer-AGENTS.md) |

## Discovery paths

| Path | Use when |
|------|----------|
| **IDE** (Pyright) | Type checking — `discover().stub` |
| **Runtime agent** | `print(discover())` → open INDEX + task skill; `client.<Kind>.describe()` before auth |
| **MCP-only** | Narrow reads; fix single auth mode first — not a substitute for SDK traverse |
