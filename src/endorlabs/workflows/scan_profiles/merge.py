"""Pure path-list merge helpers for ScanProfile ASP path fields."""

from __future__ import annotations


def merge_path_lists(
    existing: list[str] | None,
    overlay: list[str] | None,
    *,
    mode: str = "additive",
) -> list[str]:
    """Merge path globs.

    ``additive`` (default): keep existing order; append overlay entries not
    already present (exact string match). Empty / whitespace-only overlay
    entries are skipped.

    ``replace``: return overlay only (deduped, stable), ignoring existing.
    """
    if mode not in ("additive", "replace"):
        raise ValueError(f"unsupported merge mode: {mode!r}")

    def _clean(paths: list[str] | None) -> list[str]:
        out: list[str] = []
        seen: set[str] = set()
        for raw in paths or []:
            path = str(raw).strip()
            if not path or path in seen:
                continue
            seen.add(path)
            out.append(path)
        return out

    overlay_clean = _clean(overlay)
    if mode == "replace":
        return overlay_clean

    result = _clean(existing)
    seen = set(result)
    for path in overlay_clean:
        if path not in seen:
            seen.add(path)
            result.append(path)
    return result
