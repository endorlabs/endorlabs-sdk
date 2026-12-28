"""Unit tests for scan_profiles path merge and seed resolution."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from endorlabs.workflows.scan_profiles.merge import merge_path_lists
from endorlabs.workflows.scan_profiles.sync_paths import (
    MISSING_SEED_MESSAGE,
    MissingSeedError,
    load_supplement_globs,
    resolve_seed_globs,
    sync_excluded_paths,
)


def test_merge_additive_preserves_order_and_dedupes() -> None:
    existing = ["a/**", "b/**"]
    overlay = ["b/**", "c/**", "a/**"]
    assert merge_path_lists(existing, overlay) == ["a/**", "b/**", "c/**"]


def test_merge_additive_handles_none_and_blanks() -> None:
    assert merge_path_lists(None, None) == []
    assert merge_path_lists(["x"], ["", "  ", "y"]) == ["x", "y"]


def test_merge_replace() -> None:
    assert merge_path_lists(["a", "b"], ["b", "c"], mode="replace") == ["b", "c"]


def test_merge_rejects_unknown_mode() -> None:
    with pytest.raises(ValueError, match="unsupported merge mode"):
        merge_path_lists(["a"], ["b"], mode="subtract")


def test_load_supplement_globs(tmp_path: Path) -> None:
    path = tmp_path / "ex.txt"
    path.write_text("# comment\nfoo/**\n\nbar/**\n", encoding="utf-8")
    assert load_supplement_globs(excludes_file=path, exclude=["baz/**"]) == [
        "foo/**",
        "bar/**",
        "baz/**",
    ]


def _profile(
    *,
    uuid: str,
    name: str,
    namespace: str = "tenant",
    excluded: list[str] | None = None,
    is_default: bool = False,
) -> SimpleNamespace:
    return SimpleNamespace(
        uuid=uuid,
        meta=SimpleNamespace(name=name),
        tenant_meta=SimpleNamespace(namespace=namespace),
        spec=SimpleNamespace(
            is_default=is_default,
            automated_scan_parameters=SimpleNamespace(
                excluded_paths=list(excluded or [])
            ),
        ),
    )


class _FakeScanProfileFacade:
    def __init__(self, profiles: list[Any]) -> None:
        super().__init__()
        self._profiles = profiles
        self.updates: list[dict[str, Any]] = []

    def list(self, **kwargs: Any) -> list[Any]:
        filt = kwargs.get("filter")
        if not filt:
            return list(self._profiles)
        return [
            profile
            for profile in self._profiles
            if (
                f'uuid=="{profile.uuid}"' in str(filt)
                or f'meta.name=="{profile.meta.name}"' in str(filt)
                or ("spec.is_default==true" in str(filt) and profile.spec.is_default)
            )
        ]

    def get(self, uuid: str, **kwargs: Any) -> Any:
        for profile in self._profiles:
            if profile.uuid == uuid:
                return profile
        raise LookupError(uuid)

    def update(
        self,
        id_or_resource: Any,
        payload: Any = None,
        *,
        update_mask: str | None = None,
        namespace: str | None = None,
        **kwargs: Any,
    ) -> Any:
        self.updates.append(
            {
                "id": id_or_resource,
                "payload": payload,
                "update_mask": update_mask,
                "namespace": namespace,
            }
        )
        return id_or_resource


class _FakeClient:
    def __init__(self, profiles: list[Any]) -> None:
        super().__init__()
        self.tenant = "tenant"
        self.ScanProfile = _FakeScanProfileFacade(profiles)
        self.Project = SimpleNamespace(list=lambda **_kw: [])


def test_resolve_seed_requires_explicit_mode() -> None:
    client = _FakeClient([])
    with pytest.raises(MissingSeedError) as exc_info:
        resolve_seed_globs(client, from_profile=None, from_all_profiles=False)
    assert MISSING_SEED_MESSAGE in str(exc_info.value)


def test_resolve_seed_from_profile() -> None:
    src = _profile(uuid="aaaaaaaaaaaaaaaaaaaaaaaa", name="src", excluded=["a/**"])
    other = _profile(uuid="bbbbbbbbbbbbbbbbbbbbbbbb", name="other", excluded=["b/**"])
    client = _FakeClient([src, other])
    seed, mode, source = resolve_seed_globs(
        client, from_profile="src", from_all_profiles=False
    )
    assert mode == "from_profile"
    assert source == src.uuid
    assert seed == ["a/**"]


def test_resolve_seed_from_all_profiles_dedupes() -> None:
    first = _profile(
        uuid="aaaaaaaaaaaaaaaaaaaaaaaa", name="p1", excluded=["a/**", "b/**"]
    )
    second = _profile(
        uuid="bbbbbbbbbbbbbbbbbbbbbbbb", name="p2", excluded=["b/**", "c/**"]
    )
    client = _FakeClient([first, second])
    seed, mode, source = resolve_seed_globs(
        client, from_profile=None, from_all_profiles=True
    )
    assert mode == "from_all_profiles"
    assert source is None
    assert seed == ["a/**", "b/**", "c/**"]


def test_sync_dry_run_from_profile_skips_source_and_batches() -> None:
    src = _profile(
        uuid="aaaaaaaaaaaaaaaaaaaaaaaa",
        name="src",
        excluded=["shared/**", "only-src/**"],
    )
    first = _profile(uuid="bbbbbbbbbbbbbbbbbbbbbbbb", name="t1", excluded=["shared/**"])
    second = _profile(uuid="cccccccccccccccccccccccc", name="t2", excluded=[])
    third = _profile(uuid="dddddddddddddddddddddddd", name="t3", excluded=[])
    client = _FakeClient([src, first, second, third])

    result = sync_excluded_paths(
        client,
        tenant="tenant",
        from_profile="src",
        batch=1,
        apply=False,
        results_dir=None,
    )
    by_name = {row.profile_name: row for row in result.rows}
    assert by_name["src"].status == "skipped_source"
    would = [row for row in result.rows if row.status == "would_update"]
    assert len(would) == 1
    assert would[0].added_count >= 1


def test_sync_apply_updates_mask(tmp_path: Path) -> None:
    src = _profile(uuid="aaaaaaaaaaaaaaaaaaaaaaaa", name="src", excluded=["x/**"])
    target = _profile(uuid="bbbbbbbbbbbbbbbbbbbbbbbb", name="tgt", excluded=[])
    client = _FakeClient([src, target])
    result = sync_excluded_paths(
        client,
        tenant="tenant",
        from_profile="src",
        apply=True,
        batch=10,
        results_dir=tmp_path,
    )
    assert result.updated == 1
    assert client.ScanProfile.updates
    assert (
        client.ScanProfile.updates[0]["update_mask"]
        == "spec.automated_scan_parameters.excluded_paths"
    )
    assert client.ScanProfile.updates[0]["namespace"] == "tenant"
    assert result.results_csv
    assert Path(result.results_csv).is_file()


def test_sync_csv_unresolved_profile_records_error(tmp_path: Path) -> None:
    src = _profile(uuid="aaaaaaaaaaaaaaaaaaaaaaaa", name="src", excluded=["x/**"])
    client = _FakeClient([src])
    csv_path = tmp_path / "profiles.csv"
    csv_path.write_text("name\nuuid-missing\n", encoding="utf-8")
    result = sync_excluded_paths(
        client,
        tenant="tenant",
        from_profile="src",
        csv_path=csv_path,
        apply=False,
        results_dir=None,
    )
    assert result.errors == 1
    assert result.rows[0].status == "error"
    assert result.rows[0].profile_name == "uuid-missing"
    assert "not found" in result.rows[0].error.lower()
