"""Additive ScanProfile ``excluded_paths`` sync (paths module)."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from endorlabs.resources.scan_profile import (
    AutomatedScanParameters,
    ScanProfileSpecUpdate,
    UpdateScanProfilePayload,
)
from endorlabs.workflows.scan_profiles.common import (
    dig,
    get_excluded_paths,
    list_scan_profiles,
    profile_is_default,
    profile_name,
    profile_namespace,
    profile_uuid,
    resolve_scan_profile,
)
from endorlabs.workflows.scan_profiles.merge import merge_path_lists

if TYPE_CHECKING:
    from endorlabs import Client

MISSING_SEED_MESSAGE = (
    "sync-exclusions requires --from-profile <name|uuid> to propagate "
    "exclusions from an existing ScanProfile. To concatenate excluded_paths "
    "from ALL ScanProfiles (deduped) and distribute that set, pass "
    "--from-all-profiles."
)

EXCLUDED_PATHS_MASK = "spec.automated_scan_parameters.excluded_paths"
SeedMode = Literal["from_profile", "from_all_profiles"]
RowStatus = Literal[
    "already_synced",
    "would_update",
    "updated",
    "skipped_source",
    "error",
]


class MissingSeedError(ValueError):
    """Raised when neither ``--from-profile`` nor ``--from-all-profiles`` is set."""

    def __init__(self, message: str = MISSING_SEED_MESSAGE) -> None:
        """Store the operator-facing missing-seed message."""
        super().__init__(message)


def _utc_stamp() -> str:
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


def _norm_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def load_supplement_globs(
    *,
    excludes_file: Path | None = None,
    exclude: list[str] | None = None,
) -> list[str]:
    """Load optional supplement globs (never a standalone seed)."""
    out: list[str] = []
    if excludes_file is not None:
        text = Path(excludes_file).read_text(encoding="utf-8")
        for line in text.splitlines():
            item = line.strip()
            if not item or item.startswith("#"):
                continue
            out.append(item)
    for glob in exclude or []:
        item = str(glob).strip()
        if item:
            out.append(item)
    return out


def resolve_seed_globs(
    client: Client,
    *,
    from_profile: str | None,
    from_all_profiles: bool,
    supplements: list[str] | None = None,
    all_profiles: list[object] | None = None,
) -> tuple[list[str], SeedMode, str | None]:
    """Build the seed exclusion list.

    Returns ``(seed_globs, seed_mode, source_profile_uuid_or_none)``.
    """
    if from_profile and from_all_profiles:
        raise ValueError("pass only one of --from-profile or --from-all-profiles")
    if not from_profile and not from_all_profiles:
        raise MissingSeedError

    profiles = all_profiles if all_profiles is not None else list_scan_profiles(client)
    source_uuid: str | None = None
    seed: list[str]

    if from_profile:
        source = resolve_scan_profile(client, from_profile)
        source_uuid = profile_uuid(source)
        seed = list(get_excluded_paths(source))
        mode: SeedMode = "from_profile"
    else:
        seed = []
        for profile in profiles:
            seed.extend(get_excluded_paths(profile))
        seed = merge_path_lists([], seed, mode="additive")
        mode = "from_all_profiles"

    if supplements:
        seed = merge_path_lists(seed, supplements, mode="additive")
    return seed, mode, source_uuid


@dataclass
class SelectResult:
    """Selected target profiles plus resolve failures."""

    profiles: list[object] = field(default_factory=list[object])
    errors: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]])


def _csv_ref(raw: dict[str | None, str | None]) -> str:
    keyed = {_norm_key(key): (value or "").strip() for key, value in raw.items() if key}
    return (
        keyed.get("scanprofileuuid")
        or keyed.get("uuid")
        or keyed.get("scanprofile")
        or keyed.get("name")
        or keyed.get("profilename")
        or ""
    )


def _profiles_from_csv(client: Client, csv_path: Path) -> SelectResult:
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    result = SelectResult()
    if not rows:
        return result
    seen: set[str] = set()
    for raw in rows:
        ref = _csv_ref(raw)
        if not ref:
            continue
        try:
            profile = resolve_scan_profile(client, ref)
        except (LookupError, ValueError, OSError) as exc:
            result.errors.append((ref, str(exc)))
            continue
        except Exception as exc:
            result.errors.append((ref, str(exc)))
            continue
        uid = profile_uuid(profile)
        if uid and uid not in seen:
            seen.add(uid)
            result.profiles.append(profile)
    return result


def _profiles_from_projects(
    client: Client,
    *,
    project_filter: str | None,
    project_tag: str | None,
    include_default: bool,
) -> SelectResult:
    parts: list[str] = []
    if project_filter:
        parts.append(f"({project_filter})")
    if project_tag:
        parts.append(f'meta.tags contains ["{project_tag}"]')
    filt = " and ".join(parts) if parts else None
    kwargs: dict[str, str | bool] = {"traverse": True}
    if filt:
        kwargs["filter"] = filt
    result = SelectResult()
    uuids: set[str] = set()
    for project in client.Project.list(**kwargs):
        scan_profile_uuid = dig(project, "spec", "scan_profile_uuid")
        if scan_profile_uuid:
            uuids.add(str(scan_profile_uuid))
    for uid in sorted(uuids):
        try:
            result.profiles.append(resolve_scan_profile(client, uid))
        except (LookupError, ValueError, OSError) as exc:
            result.errors.append((uid, str(exc)))
        except Exception as exc:
            result.errors.append((uid, str(exc)))
    if include_default:
        defaults = list_scan_profiles(client, filter="spec.is_default==true")
        seen = {profile_uuid(profile) for profile in result.profiles}
        for default in defaults:
            uid = profile_uuid(default)
            if uid and uid not in seen:
                result.profiles.append(default)
                seen.add(uid)
    return result


def select_target_profiles(
    client: Client,
    *,
    csv_path: Path | None = None,
    filter: str | None = None,
    project_filter: str | None = None,
    project_tag: str | None = None,
    include_default: bool = False,
    all_profiles: list[object] | None = None,
) -> SelectResult:
    """Select ScanProfiles to update."""
    if csv_path is not None:
        return _profiles_from_csv(client, csv_path)
    if project_filter or project_tag:
        return _profiles_from_projects(
            client,
            project_filter=project_filter,
            project_tag=project_tag,
            include_default=include_default,
        )
    if filter:
        return SelectResult(profiles=list_scan_profiles(client, filter=filter))
    if all_profiles is not None:
        return SelectResult(profiles=list(all_profiles))
    return SelectResult(profiles=list_scan_profiles(client))


@dataclass
class SyncPathRow:
    """One planned / applied profile update."""

    profile_name: str
    profile_uuid: str
    namespace: str
    is_default: bool
    before_count: int
    after_count: int
    added_count: int
    added_sample: str
    status: RowStatus
    error: str = ""
    mode: str = "dryrun"
    seed_mode: SeedMode = "from_profile"
    before_paths: list[str] = field(default_factory=list[str])
    after_paths: list[str] = field(default_factory=list[str])
    added_paths: list[str] = field(default_factory=list[str])

    def to_csv_dict(self) -> dict[str, Any]:
        """Return a CSV-serializable mapping for this row."""
        return {
            "profile_name": self.profile_name,
            "profile_uuid": self.profile_uuid,
            "namespace": self.namespace,
            "is_default": self.is_default,
            "before_count": self.before_count,
            "after_count": self.after_count,
            "added_count": self.added_count,
            "added_sample": self.added_sample,
            "status": self.status,
            "error": self.error,
            "mode": self.mode,
            "seed_mode": self.seed_mode,
        }


@dataclass
class SyncPathsResult:
    """Outcome of ``sync_excluded_paths``."""

    tenant: str
    seed_mode: SeedMode
    seed_count: int
    source_profile_uuid: str | None
    apply: bool
    rows: list[SyncPathRow] = field(default_factory=list[SyncPathRow])
    results_csv: str | None = None
    summary_json: str | None = None
    message: str = ""

    @property
    def would_update(self) -> int:
        """Count rows that would change on apply."""
        return sum(1 for row in self.rows if row.status == "would_update")

    @property
    def updated(self) -> int:
        """Count rows written on apply."""
        return sum(1 for row in self.rows if row.status == "updated")

    @property
    def already_synced(self) -> int:
        """Count rows that already contain the seed globs."""
        return sum(1 for row in self.rows if row.status == "already_synced")

    @property
    def errors(self) -> int:
        """Count rows that failed resolve or update."""
        return sum(1 for row in self.rows if row.status == "error")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable summary of this result."""
        return {
            "tenant": self.tenant,
            "seed_mode": self.seed_mode,
            "seed_count": self.seed_count,
            "source_profile_uuid": self.source_profile_uuid,
            "apply": self.apply,
            "would_update": self.would_update,
            "updated": self.updated,
            "already_synced": self.already_synced,
            "skipped_source": sum(
                1 for row in self.rows if row.status == "skipped_source"
            ),
            "errors": self.errors,
            "rows": len(self.rows),
            "results_csv": self.results_csv,
            "summary_json": self.summary_json,
            "message": self.message,
        }


def _error_row(
    *,
    ref: str,
    error: str,
    seed_mode: SeedMode,
    mode_label: str,
) -> SyncPathRow:
    return SyncPathRow(
        profile_name=ref,
        profile_uuid="",
        namespace="",
        is_default=False,
        before_count=0,
        after_count=0,
        added_count=0,
        added_sample="",
        status="error",
        error=error[:500],
        mode=mode_label,
        seed_mode=seed_mode,
    )


def _apply_excluded_paths(
    client: Client,
    profile: object,
    new_paths: list[str],
) -> None:
    """PATCH only ``excluded_paths`` under ASP."""
    uid = profile_uuid(profile)
    ns = profile_namespace(profile) or None
    payload = UpdateScanProfilePayload(
        spec=ScanProfileSpecUpdate(
            automated_scan_parameters=AutomatedScanParameters(excluded_paths=new_paths)
        )
    )
    _ = client.ScanProfile.update(
        uid,
        payload,
        update_mask=EXCLUDED_PATHS_MASK,
        namespace=ns,
    )


def _plan_row(
    profile: object,
    *,
    seed: list[str],
    seed_mode: SeedMode,
    mode_label: str,
) -> SyncPathRow:
    before = get_excluded_paths(profile)
    after = merge_path_lists(before, seed, mode="additive")
    before_set = set(before)
    added = [path for path in after if path not in before_set]
    return SyncPathRow(
        profile_name=profile_name(profile),
        profile_uuid=profile_uuid(profile),
        namespace=profile_namespace(profile),
        is_default=profile_is_default(profile),
        before_count=len(before),
        after_count=len(after),
        added_count=len(added),
        added_sample=";".join(added[:5]),
        status="already_synced",
        mode=mode_label,
        seed_mode=seed_mode,
        before_paths=before,
        after_paths=after,
        added_paths=added,
    )


def _write_results(result: SyncPathsResult, results_dir: Path, mode_label: str) -> None:
    out = Path(results_dir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = _utc_stamp()
    csv_out = out / f"sync_exclusions_{stamp}_{mode_label}.csv"
    json_out = out / f"sync_exclusions_{stamp}_{mode_label}_summary.json"
    fieldnames = list(
        SyncPathRow(
            profile_name="",
            profile_uuid="",
            namespace="",
            is_default=False,
            before_count=0,
            after_count=0,
            added_count=0,
            added_sample="",
            status="already_synced",
        )
        .to_csv_dict()
        .keys()
    )
    with csv_out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in result.rows:
            writer.writerow(row.to_csv_dict())
    json_out.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
    result.results_csv = str(csv_out)
    result.summary_json = str(json_out)
    result.message += f" results_csv={csv_out}"


def sync_excluded_paths(
    client: Client,
    *,
    tenant: str,
    from_profile: str | None = None,
    from_all_profiles: bool = False,
    excludes_file: Path | None = None,
    exclude: list[str] | None = None,
    csv_path: Path | None = None,
    filter: str | None = None,
    project_filter: str | None = None,
    project_tag: str | None = None,
    include_default: bool = False,
    include_source: bool = False,
    batch: int = 35,
    apply: bool = False,
    results_dir: Path | None = None,
) -> SyncPathsResult:
    """Plan (and optionally apply) additive ``excluded_paths`` sync."""
    if batch < 1:
        raise ValueError("batch must be >= 1")

    all_profiles = list_scan_profiles(client)
    supplements = load_supplement_globs(excludes_file=excludes_file, exclude=exclude)
    seed, seed_mode, source_uuid = resolve_seed_globs(
        client,
        from_profile=from_profile,
        from_all_profiles=from_all_profiles,
        supplements=supplements,
        all_profiles=all_profiles,
    )

    selected = select_target_profiles(
        client,
        csv_path=csv_path,
        filter=filter,
        project_filter=project_filter,
        project_tag=project_tag,
        include_default=include_default,
        all_profiles=all_profiles,
    )

    mode_label = "apply" if apply else "dryrun"
    rows: list[SyncPathRow] = [
        _error_row(ref=ref, error=error, seed_mode=seed_mode, mode_label=mode_label)
        for ref, error in selected.errors
    ]
    mutated = 0

    for profile in selected.profiles:
        uid = profile_uuid(profile)
        base = _plan_row(profile, seed=seed, seed_mode=seed_mode, mode_label=mode_label)

        if (
            seed_mode == "from_profile"
            and source_uuid
            and uid == source_uuid
            and not include_source
        ):
            base.status = "skipped_source"
            rows.append(base)
            continue

        if not base.added_paths:
            base.status = "already_synced"
            rows.append(base)
            continue

        if mutated >= batch:
            break

        if not apply:
            base.status = "would_update"
            mutated += 1
            rows.append(base)
            continue

        try:
            _apply_excluded_paths(client, profile, base.after_paths)
            base.status = "updated"
            mutated += 1
        except Exception as exc:
            base.status = "error"
            base.error = str(exc)[:500]
        rows.append(base)

    result = SyncPathsResult(
        tenant=tenant,
        seed_mode=seed_mode,
        seed_count=len(seed),
        source_profile_uuid=source_uuid,
        apply=apply,
        rows=rows,
    )
    result.message = (
        f"seed_mode={seed_mode} seed_globs={len(seed)} "
        f"rows={len(rows)} would_update={result.would_update} "
        f"updated={result.updated} already_synced={result.already_synced} "
        f"errors={result.errors} mode={mode_label}"
    )

    if results_dir is not None:
        _write_results(result, Path(results_dir), mode_label)

    return result
