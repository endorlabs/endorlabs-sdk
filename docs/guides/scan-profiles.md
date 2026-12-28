# ScanProfile exclusions (`endor-scan-profiles`)

Additive merge of ScanProfile `spec.automated_scan_parameters.excluded_paths`.
The CLI is dry-run by default; pass `--apply` to persist masked updates.

`v1` ships one subcommand: `sync-exclusions`. Workflows are not semver-protected
through 0.x — pin versions if you depend on this CLI.

## Behavior

- A **seed is required**: `--from-profile <name|uuid>` (default operator path)
  or `--from-all-profiles` (concatenate/dedupe `excluded_paths` from every
  ScanProfile, then distribute that set). `--exclude` / `--excludes-file` only
  supplement a seed.
- Merge is **additive**. Existing globs stay; missing seed globs are appended.
- Updates PATCH `spec.automated_scan_parameters.excluded_paths` using
  `namespace=` from the target profile.
- `--from-profile` skips the source profile unless `--include-source` is set.
- `--batch` caps how many profiles this run mutates (default **35**).

Missing seed exits **2** with a reminder to pass `--from-profile` or
`--from-all-profiles`.

## Auth

Non-interactive only. Refresh first, then run with env or shared CLI overrides
(`endorlabs.workflows.common.cli_client`):

| Source | How |
|--------|-----|
| Env | `uv run --env-file .env endor-scan-profiles sync-exclusions -n example-tenant --from-profile seed-profile` |
| Bearer | `--token` (else `ENDOR_TOKEN`) |
| API key | `--api-key` + `--api-secret` (else `ENDOR_API_CREDENTIALS_*`) |
| Host | `--api` (else `ENDOR_API`) |

```bash
uv run endor-auth refresh --method sso -n <tenant>
uv run --env-file .env endor-scan-profiles sync-exclusions \
  -n example-tenant --from-profile seed-profile
```

Interactive SSO/browser stays on `endor-auth refresh` — this CLI does not open a
browser. One auth mode per dotenv (token **or** key pair). `-n` is the tenant
namespace root for the session.

## CLI

```bash
# Dry-run (default): preview additive merge from one profile
uv run --env-file .env endor-scan-profiles sync-exclusions \
  -n example-tenant --from-profile seed-profile

# Persist updates
uv run --env-file .env endor-scan-profiles sync-exclusions \
  -n example-tenant --from-profile seed-profile --apply

# Distribute the union of excluded_paths from every ScanProfile
uv run --env-file .env endor-scan-profiles sync-exclusions \
  -n example-tenant --from-all-profiles

# Optional supplement globs (never a standalone seed)
uv run --env-file .env endor-scan-profiles sync-exclusions \
  -n example-tenant --from-profile seed-profile \
  --excludes-file extra-globs.txt --exclude '**/vendor/**'
```

| Flag | Role |
|------|------|
| `-n` / `--tenant` | Tenant namespace root (required) |
| `--from-profile` | Seed ScanProfile name or UUID |
| `--from-all-profiles` | Seed = deduped union of all profile `excluded_paths` |
| `--excludes-file` / `--exclude` | Supplement globs (repeatable `--exclude`) |
| `--csv` | Optional ScanProfile selection CSV (`uuid` / `name` columns) |
| `--filter` | Optional ScanProfile list filter |
| `--project-filter` / `--project-tag` | Select targets via Project rows (`scan_profile_uuid`) |
| `--include-default` | With project selection, also include the `is_default` profile |
| `--include-source` | With `--from-profile`, also update the source profile |
| `-b` / `--batch` | Max profiles to mutate this run (default 35) |
| `--apply` | Persist updates (omit for dry-run) |
| `--results-dir` | Results CSV + summary JSON (default `.endorlabs/tasks/<slug>-<date>/scan-profiles/`) |

## Output

Dry-run and `--apply` write a results CSV plus summary JSON under
`.endorlabs/tasks/<slug>-<YYYY-MM-DD>/scan-profiles/` unless `--results-dir` is
set. Row status is one of `already_synced`, `would_update`, `updated`,
`skipped_source`, or `error`.

## Library

```python
from endorlabs.workflows.scan_profiles import sync_excluded_paths

result = sync_excluded_paths(
    client,
    tenant="example-tenant",
    from_profile="seed-profile",
    apply=False,
)
print(result.message)
```

## Out of scope

- Replacing or shrinking existing `excluded_paths`
- Creating ScanProfiles
- Mutating other ScanProfile fields
- Estate-wide `endor-estate pull`
