"""Shared ScanProfile resolve / dump helpers for scan_profiles workflows."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from endorlabs import Client

_UUID_RE = re.compile(r"^[0-9a-f]{24}$", re.IGNORECASE)


def as_dict(obj: object) -> dict[str, Any]:
    """Normalize a resource or mapping to a plain dict."""
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return cast("dict[str, Any]", obj)
    dump = getattr(obj, "model_dump", None)
    if callable(dump):
        dumped = dump(mode="python", exclude_none=False)
        if isinstance(dumped, dict):
            return cast("dict[str, Any]", dumped)
    return {}


def dig(obj: object, *keys: str, default: object = None) -> object:
    """Walk attribute/dict keys; return ``default`` on miss."""
    cur: object = obj
    for key in keys:
        if cur is None:
            return default
        if isinstance(cur, dict):
            mapping = cast("dict[str, object]", cur)
            cur = mapping.get(key, default)
        else:
            cur = getattr(cur, key, default)
    return cur


def profile_uuid(profile: object) -> str:
    """Return the ScanProfile UUID, or empty string."""
    return str(dig(profile, "uuid") or "")


def profile_name(profile: object) -> str:
    """Return ``meta.name``, or empty string."""
    return str(dig(profile, "meta", "name") or "")


def profile_namespace(profile: object) -> str:
    """Return the profile namespace from ``tenant_meta`` or ``namespace``."""
    return str(
        dig(profile, "tenant_meta", "namespace") or dig(profile, "namespace") or ""
    )


def profile_is_default(profile: object) -> bool:
    """Return whether ``spec.is_default`` is set."""
    return bool(dig(profile, "spec", "is_default"))


def get_excluded_paths(profile: object) -> list[str]:
    """Return ``spec.automated_scan_parameters.excluded_paths`` (empty if unset)."""
    raw = dig(profile, "spec", "automated_scan_parameters", "excluded_paths")
    if not raw:
        return []
    if not isinstance(raw, list):
        return []
    paths = cast("list[object]", raw)
    return [str(item) for item in paths if str(item).strip()]


def list_scan_profiles(
    client: Client,
    *,
    filter: str | None = None,
    traverse: bool = True,
) -> list[object]:
    """List ScanProfiles under the client tenant (deduped by uuid)."""
    kwargs: dict[str, str | bool] = {"traverse": traverse}
    if filter:
        kwargs["filter"] = filter
    seen: set[str] = set()
    out: list[object] = []
    for profile in client.ScanProfile.list(**kwargs):
        uid = profile_uuid(profile)
        if not uid or uid in seen:
            continue
        seen.add(uid)
        out.append(profile)
    return out


def resolve_scan_profile(client: Client, ref: str) -> object:
    """Resolve a ScanProfile by UUID or exact ``meta.name`` (traverse)."""
    ref = (ref or "").strip()
    if not ref:
        raise ValueError("scan profile ref is empty")
    if _UUID_RE.match(ref):
        hits = list_scan_profiles(client, filter=f'uuid=="{ref}"')
        if hits:
            return hits[0]
        return client.ScanProfile.get(ref)

    hits = list_scan_profiles(client, filter=f'meta.name=="{ref}"')
    if not hits:
        raise LookupError(f"ScanProfile not found: {ref!r}")
    if len(hits) > 1:
        tenant = getattr(client, "tenant", None) or ""
        rooted = [hit for hit in hits if profile_namespace(hit) == tenant]
        if len(rooted) == 1:
            return rooted[0]
        names = ", ".join(
            f"{profile_name(hit)}@{profile_namespace(hit)}" for hit in hits[:5]
        )
        raise LookupError(
            f"multiple ScanProfiles named {ref!r} ({len(hits)}); "
            f"pass uuid instead. matches: {names}"
        )
    return hits[0]
