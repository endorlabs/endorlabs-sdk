"""Fetch and summarize ScanProfile + provisioned toolchain config for triage.

Agents must treat attached ScanProfile fetches as automatic on project resolve /
``pull_scan_results``. Summaries stay customer-plane fields only (env vars,
toolchain presence and pins, provisioned toolchains on the ScanResult).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from endorlabs.workflows.wire_access import nested_dict, nested_str

from .manifest_extract import extract_project_profile_refs


def _as_dict(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return cast("dict[str, Any]", obj)
    if hasattr(obj, "model_dump"):
        dumped = obj.model_dump(mode="json")
        return cast("dict[str, Any]", dumped) if isinstance(dumped, dict) else {}
    return {}


def _as_mapping(obj: Any) -> Mapping[str, Any] | None:
    if isinstance(obj, Mapping):
        return cast("Mapping[str, Any]", obj)
    return None


def _toolchain_language_blocks(toolchain_profile: Mapping[str, Any]) -> dict[str, Any]:
    """Flatten first OS/arch language toolchain maps under a ScanProfile."""
    os_map = _as_mapping(toolchain_profile.get("os"))
    if os_map is None:
        return {}
    out: dict[str, Any] = {}
    for os_name_raw, os_body_raw in os_map.items():
        os_name = str(os_name_raw)
        os_body = _as_mapping(os_body_raw)
        if os_body is None:
            continue
        arch_map = _as_mapping(os_body.get("arch"))
        if arch_map is None:
            continue
        for arch_name_raw, arch_body_raw in arch_map.items():
            arch_name = str(arch_name_raw)
            arch_body = _as_mapping(arch_body_raw)
            if arch_body is None:
                continue
            for key_raw, value_raw in arch_body.items():
                key = str(key_raw)
                if not key.endswith("_tool_chain"):
                    continue
                value = _as_mapping(value_raw)
                if value is None:
                    continue
                lang = key[: -len("_tool_chain")]
                fields_set = sorted(
                    str(k) for k, v in value.items() if v not in (None, {}, [])
                )
                out[lang] = {
                    "os": os_name,
                    "arch": arch_name,
                    "fields_set": fields_set,
                    "tool_chain": dict(value),
                }
    return out


def summarize_javascript_tool_chain(jt: Mapping[str, Any] | None) -> dict[str, Any]:
    """Presence-oriented summary of a javascript_tool_chain object."""
    if jt is None or not jt:
        return {
            "present": False,
            "nodejs_version": None,
            "pnpm_version": None,
            "yarn_version": None,
            "rush_version": None,
            "npm_package_names": [],
        }
    npm = _as_mapping(jt.get("npm_packages"))
    npm_names: list[str] = sorted(str(k) for k in npm) if npm is not None else []

    def _ver_name(block: Any) -> str | None:
        mapped = _as_mapping(block)
        if mapped is None:
            return None
        name = mapped.get("name")
        name_map = _as_mapping(name)
        if name_map is not None:
            value = name_map.get("value")
            return str(value) if value is not None else None
        return str(name) if name is not None else None

    return {
        "present": True,
        "nodejs_version": _ver_name(jt.get("nodejs_version")),
        "pnpm_version": _ver_name(jt.get("pnpm_version")),
        "yarn_version": _ver_name(jt.get("yarn_version")),
        "rush_version": _ver_name(jt.get("rush_version")),
        "npm_package_names": npm_names,
    }


def summarize_scan_profile(profile: Mapping[str, Any] | Any) -> dict[str, Any]:
    """Allowlisted ScanProfile config: env + toolchain presence/configuration."""
    d = _as_dict(profile)
    meta = nested_dict(d, "meta")
    spec = nested_dict(d, "spec")
    asp = nested_dict(spec, "automated_scan_parameters")
    tp = nested_dict(spec, "toolchain_profile")
    add_env_raw = asp.get("additional_environment_variables")
    add_env: list[str] = (
        [str(x) for x in cast("list[Any]", add_env_raw)]
        if isinstance(add_env_raw, list)
        else []
    )
    language_blocks = _toolchain_language_blocks(tp)
    js_block_raw = language_blocks.get("javascript")
    js_block = _as_mapping(js_block_raw) or {}
    js_tc_raw = js_block.get("tool_chain")
    js_tc = _as_mapping(js_tc_raw)
    js_summary = summarize_javascript_tool_chain(js_tc)
    toolchain_empty = not language_blocks
    return {
        "uuid": d.get("uuid") or meta.get("uuid"),
        "name": meta.get("name"),
        "namespace": nested_str(d, "tenant_meta", "namespace") or None,
        "additional_environment_variables": add_env,
        "toolchain_profile_empty": toolchain_empty,
        "toolchain_languages": sorted(language_blocks.keys()),
        "javascript_tool_chain": js_summary,
        "checks": {
            "profile_fetched": True,
            "has_additional_environment_variables": bool(add_env),
            "has_toolchain_configuration": not toolchain_empty,
            "javascript_toolchain_present": bool(js_summary.get("present")),
            "javascript_rush_version_set": bool(js_summary.get("rush_version")),
        },
    }


def summarize_provisioned_toolchains(
    scan_result: Mapping[str, Any] | Any,
) -> dict[str, Any]:
    """Summarize toolchains actually provisioned on a ScanResult (customer plane)."""
    d = _as_dict(scan_result)
    spec = nested_dict(d, "spec")
    prov = nested_dict(spec, "provisioning_result")
    tc = nested_dict(prov, "tool_chains")
    jt = nested_dict(tc, "javascript_tool_chain")
    embedded_profile = prov.get("scan_profile")
    embedded_map = _as_mapping(embedded_profile)
    embedded_summary = (
        summarize_scan_profile(embedded_map)
        if embedded_map is not None and bool(embedded_map)
        else None
    )
    js = summarize_javascript_tool_chain(jt or None)
    return {
        "tool_chains_source": prov.get("tool_chains_source")
        or spec.get("tool_chains_source"),
        "has_embedded_scan_profile": bool(embedded_profile),
        "embedded_scan_profile": embedded_summary,
        "javascript_tool_chain": js,
        "checks": {
            "provisioning_result_present": bool(prov),
            "javascript_toolchain_present": bool(js.get("present")),
            "javascript_rush_version_set": bool(js.get("rush_version")),
            "nodejs_version_set": bool(js.get("nodejs_version")),
        },
    }


def fetch_project_scan_profiles(
    client: Any,
    project: Mapping[str, Any] | Any,
    *,
    warnings_out: list[str] | None = None,
) -> dict[str, Any]:
    """Always resolve attached ScanProfile (and note missing toolchain config).

    Fetches ``Project.spec.scan_profile_uuid`` when set. Also records
    ``toolchain_profile_uuid`` refs. Returns a triage payload with
    ``project_profile_refs``, ``scan_profiles`` (fetched summaries), and
    ``checks`` for agents to cite before blaming CI-only config.
    """
    warnings = warnings_out if warnings_out is not None else []
    refs = extract_project_profile_refs(project)
    ns = refs.get("namespace")
    scan_uuid = refs.get("scan_profile_uuid")
    fetched: list[dict[str, Any]] = []
    fetch_errors: list[str] = []

    if scan_uuid:
        try:
            profile = client.ScanProfile.get(str(scan_uuid), namespace=str(ns or ""))
            fetched.append(summarize_scan_profile(profile))
        except Exception as exc:
            # Triage must continue when profile get fails.
            msg = f"scan_profile_get_failed:{scan_uuid}:{type(exc).__name__}"
            fetch_errors.append(msg)
            warnings.append(msg)

    toolchain_uuid = refs.get("toolchain_profile_uuid")
    primary: dict[str, Any] | None = fetched[0] if fetched else None
    primary_js = (
        cast("dict[str, Any]", primary.get("javascript_tool_chain") or {})
        if primary is not None
        else {}
    )
    checks = {
        "scan_profile_uuid_set": bool(scan_uuid),
        "toolchain_profile_uuid_set": bool(toolchain_uuid),
        "scan_profile_fetched": bool(fetched),
        "has_additional_environment_variables": bool(
            primary and primary.get("additional_environment_variables")
        ),
        "has_toolchain_configuration": bool(
            primary and not primary.get("toolchain_profile_empty", True)
        ),
        "javascript_toolchain_present": bool(primary_js.get("present")),
        "javascript_rush_version_set": bool(primary_js.get("rush_version")),
    }
    return {
        "project_profile_refs": refs,
        "scan_profiles": fetched,
        "fetch_errors": fetch_errors,
        "checks": checks,
        "agent_checklist": [
            "Confirm Project.scan_profile_uuid (attached profile only).",
            "Read additional_environment_variables on the fetched ScanProfile.",
            "Check toolchain_profile presence (empty vs language pins).",
            "For JavaScript: node/pnpm/yarn/rush_version and npm_packages keys.",
            "Compare profile pins to ScanResult.spec.provisioning_result.tool_chains.",
            (
                "Do not blame CI-only env until profile + provisioned "
                "toolchains are cited."
            ),
        ],
    }


__all__ = [
    "fetch_project_scan_profiles",
    "summarize_javascript_tool_chain",
    "summarize_provisioned_toolchains",
    "summarize_scan_profile",
]
