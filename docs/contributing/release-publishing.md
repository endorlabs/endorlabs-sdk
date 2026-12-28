# Release and PyPI publishing

Maintainer guide for static `[project].version`, OIDC trusted publishing, and the
cut → merge → one-dispatch publish path.

## Policy (what merge does and does not)

| Event | Behavior |
|-------|----------|
| Ordinary merge to `main` | Runs [CI](../../.github/workflows/ci-pr-main.yml) only. **Does not** bump version, create a tag, or publish. |
| Release cut PR merge | Lands the already-bumped static version, changelog section, lockfile, and ship artifacts on `main`. Still **does not** publish. |
| Production publish | One manual `workflow_dispatch` of [release-tag-publish.yml](../../.github/workflows/release-tag-publish.yml) from `main` with `publish: true`, then a `pypi` approval from a reviewer other than the dispatcher. |

**Do not** auto-bump on merge to `main`. Keep version identity in a reviewed cut PR
so Endor supply-chain scans and PyPI metadata stay aligned with a human-owned
semver decision.

## Next-version train

Day-to-day SDK work lands on **`dev/<next>`**, where `<next>` is the next
unpublished version after the current public release. Open a PR from that train
into `main`. When that train PR **is** the release PR, it may carry the cut
(`[project].version`, changelog `## X.Y.Z`, lockfile, and `MANIFEST.json`
`sdk_version`). Day-to-day train commits can keep the last shipped TOML version
until that cut is intended.

Publish only from **`main`**: `release-tag-publish.yml` with `publish: true`
fails unless the checkout ref is `main` / `refs/heads/main`. The model-sync bot
opens its refresh PR against the single open `dev/X.Y.Z` train when one exists;
otherwise it targets `main`.

```mermaid
flowchart LR
  cutPR["Cut PR: version + changelog + artifacts"] --> merge[Merge to main]
  merge --> dispatch["workflow_dispatch release-tag-publish publish=true"]
  dispatch --> gate[release-build-gate]
  gate --> approve[pypi env approval]
  approve --> pub["OIDC PyPI + GitHub Release"]
```

## Version model

Release identity is the workflow `version` input and the matching git tag
`vX.Y.Z` created by the GitHub Release job. Committed **`[project].version`** is
the Endor-visible projection (endorctl’s uv plugin TOML-parses that field only).

| Layer | Source of truth |
|-------|-----------------|
| Cut on `main` | `[project].version` + `## X.Y.Z` in changelog |
| Publish | `workflow_dispatch` `version: X.Y.Z` must equal TOML |
| Wheel / PyPI metadata | Same static version at build time |
| Runtime `endorlabs.__version__` | `importlib.metadata.version("endorlabs")` |

**Between releases on `main`:** leave `[project].version` at the **last shipped**
`X.Y.Z`. Day-to-day PRs append under **Unreleased** only.

Do **not** introduce `uv-dynamic-versioning` or hatch-vcs — both leave version out
of TOML and break Endor scan identity.

| Rule | Practice |
|------|----------|
| Public releases | `X.Y.Z` only on PyPI |
| Pre-releases | Optional `X.Y.ZrcN` for tooling rehearsal; not the routine path |
| Immutable versions | Never rewrite a published PyPI version; yank + patch if needed |

## Golden path (one dispatch after merge)

1. **Land feature work** under **Unreleased** (version stays at last shipped).
2. **Open the cut PR** (or fold the cut into the shipping feature PR):
   - Promote **Unreleased** → **`## X.Y.Z`**; leave empty Unreleased headers.
   - Set `[project].version = "X.Y.Z"` and refresh `uv.lock` as needed.
   - Run `uv run python devtools/codegen/sync_agent_knowledge.py` so
     `MANIFEST.json` `sdk_version` matches.
   - Confirm OpenAPI / ship artifacts are current
     (`verify_ship_artifacts.py --fetch-spec --verify-changelog X.Y.Z`).
   - README has no version matrix; per-release OpenAPI watermarks live in
     changelog `Changed` footnotes and `registry_contract.py` provenance.
3. **Review + merge** the cut to `main`. PR CI must be green.
4. **Confirm** `main` tip is the intended release commit and `X.Y.Z` is not on PyPI:
   ```bash
   uv run python devtools/ship/check_release_ready.py --expect X.Y.Z --require-unpublished
   ```
5. **Actions → Release Tag Publish** → `workflow_dispatch`:
   - `version`: `X.Y.Z`
   - `ref`: `main`
   - `publish`: `true`
6. Confirm the build job checked out the intended merge SHA, then have a
   **different** required reviewer **approve** the pending **`pypi`**
   environment deployment. The dispatcher cannot self-approve, and repository
   admins cannot bypass the `pypi` protection rules.
7. Confirm PyPI install, GitHub Release notes/assets, and tag `vX.Y.Z`.

No second cut PR, required dry-run dispatch, TestPyPI upload, or pre-created tag.

### Cut ↔ publish convergence

| State | Source of truth | Failure if lagging |
|-------|-----------------|--------------------|
| Cut | TOML + `## X.Y.Z`; Unreleased empty of bullets | Publish gate fails |
| Sync | Live OpenAPI matches committed provenance | `release-build-gate` fails |
| Publish | PyPI + GitHub Release | Consumers still see previous version |

Treat cut merge and the first `publish: true` dispatch as one operation. If
upstream OpenAPI moves after the cut lands, refresh model-sync **before**
dispatch — do not re-cut the version unless PyPI already has it.

## Local preflight

```bash
uv sync --dev
uv run python devtools/ship/check_project_version.py --expect X.Y.Z
uv run python devtools/ship/verify_ship_artifacts.py --fetch-spec --verify-changelog X.Y.Z
uv run python devtools/codegen/sync_agent_knowledge.py --verify
uv run python devtools/ship/check_release_ready.py --expect X.Y.Z --require-unpublished
```

Optional local wheel check (not required when CI is green):

```bash
uv build
uv run twine check dist/*
uv run python devtools/ship/verify_wheel_contents.py --expect-version X.Y.Z
```

## CI workflows

### Production — `.github/workflows/release-tag-publish.yml`

- **Trigger:** `workflow_dispatch` (canonical) or push tag `v*` (build path only under current env policy).
- **Classify:** final `X.Y.Z` builds; pre-releases skip build/publish.
- **Build:** composite [release-build-gate](../../.github/actions/release-build-gate/action.yml) (ruff, pyright, unit tests, ship verify, changelog section, `uv build`, twine, wheel contents).
- **Publish:** when `publish: true` — checkout ref must be `main`; `environment: pypi` (required reviewers; prevent self-review; admins cannot bypass; **protected branches only**), OIDC upload, then GitHub Release with notes from `extract_release_notes.py`.
- **Canonical cut:** `ref: main`, `publish: true`, approve `pypi` as a reviewer other than the dispatcher.

Tag-ref deployments are rejected by the `pypi` environment even when
`PYPI_TAG_PUBLISH_ENABLED=true`. Do not rely on tag-push publish.

### Optional diagnostic — same workflow, `publish: false`

Build-only rehearsal of the production gate (artifacts uploaded; no PyPI). Use
when debugging release tooling — **not** a required step before production.

### Out of the routine path

| Workflow | Status |
|----------|--------|
| `release-testpypi.yml` | Legacy staging. Recent runs can upload then fail the smoke job (missing checkout before `setup-python-uv`). Not required before production. Fix or retire separately if index-level RC validation is still needed. |
| `release-pypi.yml` | Legacy dry-run. **Not** registered as a PyPI trusted publisher. Prefer `release-tag-publish.yml` with `publish: false`. |

### Model-sync bot — `.github/workflows/model-sync-dispatch.yml`

Opens `chore(model-sync-…)` PRs when live OpenAPI drifts. Triggers: cron every 6h,
`workflow_dispatch`, and optional `repository_dispatch` (`platform-openapi-published`).
Targets the single open `dev/X.Y.Z` train when one exists; otherwise `main`.
Does **not** bump SDK semver. Merge sync PRs before publish if upstream verify fails.

## Trusted Publishing (one-time setup)

Configure **pending** publishers before the first upload to each index (OIDC; no
API tokens). Pin `pypa/gh-action-pypi-publish` to a **release commit SHA**
(≥ v1.14.2), not a moving branch tag.

| Index | Workflow | Environment |
|-------|----------|-------------|
| pypi.org (production) | `release-tag-publish.yml` | `pypi` (required reviewers; prevent self-review; admins cannot bypass; protected branches only) |
| test.pypi.org (optional) | `release-testpypi.yml` | `testpypi` |

## Changelog at release cut

1. Collapse model-sync-only work into one **Changed** footnote or omit.
2. Rename **Unreleased** → **`## X.Y.Z`**; leave fresh empty Unreleased headers.
3. Set `[project].version = "X.Y.Z"` in the same PR.
4. Run `sync_agent_knowledge.py` so `MANIFEST.json` matches.
5. Grep removed CLI/API names; durable docs describe **current** behavior only.
6. README does not carry a version-compatibility table; point consumers at
   this changelog and `src/endorlabs/generated/registry_contract.py`.

Intake while merging PRs: [`.github/pull_request_template.md`](../../.github/pull_request_template.md)
and rule `endor-changelog`. Do not auto-generate the changelog from `git log`.

## Rollback

| Action | When |
|--------|------|
| **Yank + patch** on production PyPI | Bad installable artifact shipped — yank `X.Y.Z`, publish `X.Y.(Z+1)` |
| **Supersede without yank** | Prefer clean `X.Y.(Z+1)` when older artifacts are already superseded |
| **Do not** rewrite published prod versions | PyPI versions are immutable |

Wheels and sdists ship package content only (`packages = ["src/endorlabs"]`;
`only-packages = true`). Neither includes `tests/`, `devtools/`, or authoring
`agent-knowledge/`.

## Relation to platform (endorlabs/monorepo)

Platform staging/prod is tag-driven artifact build + Argo `targetRevision` bumps
with a human promotion gate. SDK should **borrow** explicit version selection,
artifact provenance, and a human publish gate — and **keep independent**:

- PEP 440 / PyPI OIDC release identity (not platform `v1.7.xxxx` cadence)
- Live public OpenAPI polling for model-sync (no monorepo `platform-openapi-published`
  sender is wired today; cron remains the working path)
- Registry overlay, facades, and agent-knowledge after regen

Do not copy platform GitOps, soak windows, or Argo promotion into this repo.

## Recommended follow-ups (not this release)

Documented for a later workflow cleanup; do not block the current cut:

1. Bind production build + GitHub Release tag to the same immutable merge SHA.
2. Set `PYPI_TAG_PUBLISH_ENABLED=false` (or remove tag-triggered publish intent)
   while `pypi` stays protected-branches-only.
3. Fix TestPyPI smoke checkout **or** retire `release-testpypi.yml` if unused.
4. Remove or archive `release-pypi.yml` after confirming no callers rely on it.
5. Optionally wire monorepo `repository_dispatch` for OpenAPI publish latency;
   polling already covers correctness.

## Related files

- Version: `pyproject.toml` → `[project].version`
- Production CI: `.github/workflows/release-tag-publish.yml`
- Shared gate: `.github/actions/release-build-gate/action.yml`
- Helpers: `devtools/ship/check_project_version.py`, `check_release_ready.py`,
  `verify_ship_artifacts.py`, `verify_wheel_contents.py`,
  `smoke_test_published_install.py`, `extract_release_notes.py`
