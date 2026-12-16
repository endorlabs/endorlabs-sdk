"""Scan result / scan log summary helpers for troubleshooting workflows."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, cast

from endorlabs.workflows.projects.inventory import (
    extract_run_by_system,
    scan_execution_label,
)
from endorlabs.workflows.troubleshooting_scans.manifest_extract import (
    extract_discovered_manifests,
)
from endorlabs.workflows.wire_access import dict_str, nested_dict, nested_str


def scanlog_line(message: Any) -> str:
    """Normalize a scan log message object into plain text."""
    level = str(getattr(message, "log_level", "UNKNOWN"))
    timestamp = getattr(message, "timestamp", "")
    text = getattr(message, "message", "")
    return f"{timestamp} [{level}] {text}"


def scanlog_line_has_content(line: str) -> bool:
    """Return whether a normalized or embedded scan log line carries message text."""
    stripped = line.strip()
    if not stripped:
        return False
    if stripped.startswith("{"):
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            return True
        if not isinstance(payload, dict):
            return True
        payload_dict = cast("dict[str, Any]", payload)
        msg = dict_str(payload_dict, "msg") or dict_str(payload_dict, "message")
        return bool(msg.strip())
    if "]" in stripped:
        return bool(stripped.rsplit("]", 1)[-1].strip())
    return True


def scanlog_entries_have_content(entries: Sequence[str]) -> bool:
    """Return whether any scan log line includes non-empty message text."""
    return any(scanlog_line_has_content(line) for line in entries)


# App UI: https://app.endorlabs.com/t/{namespace}/scan-history/{scan_result_uuid}
_APP_SCAN_HISTORY_URL = re.compile(
    r"^https://app\.endorlabs\.com/t/(?P<ns>[^/]+)/scan-history/(?P<uuid>[0-9a-f]{24})(?:[/?#].*)?$",
    re.IGNORECASE,
)
# Findings, versions, etc.: .../t/{namespace}/projects/{project_uuid}/...
_APP_PROJECT_URL = re.compile(
    r"^https://app\.endorlabs\.com/t/(?P<ns>[^/]+)/projects/(?P<puuid>[0-9a-f]{24})(?:/.*)?(?:[?#].*)?$",
    re.IGNORECASE,
)


def parse_app_scan_history_url(url: str) -> tuple[str, str]:
    """Parse namespace and ScanResult UUID from an Endor Labs app scan-history URL."""
    m = _APP_SCAN_HISTORY_URL.match(url.strip())
    if not m:
        raise ValueError(
            "URL must look like "
            "https://app.endorlabs.com/t/{namespace}/scan-history/{scan_result_uuid}"
        )
    return m.group("ns"), m.group("uuid")


def parse_endor_app_url(url: str) -> dict[str, str]:
    """Classify app.endorlabs.com URLs; extract fields for troubleshooting scripts.

    Routing only: pass ``--tenant`` separately (same as SDK / env). This parser does
    not infer tenant from the URL.

    Returns:
        - ``kind`` — ``"scan_history"`` or ``"project"``.
        - ``namespace`` — path segment after ``/t/`` (e.g. ``a.b.c``).
        - ``scan_result_uuid`` or ``project_uuid`` depending on ``kind``.
    """
    raw = url.strip()
    m_hist = _APP_SCAN_HISTORY_URL.match(raw)
    if m_hist:
        ns = m_hist.group("ns")
        return {
            "kind": "scan_history",
            "namespace": ns,
            "scan_result_uuid": m_hist.group("uuid"),
        }
    m_proj = _APP_PROJECT_URL.match(raw)
    if m_proj:
        ns = m_proj.group("ns")
        return {
            "kind": "project",
            "namespace": ns,
            "project_uuid": m_proj.group("puuid"),
        }
    raise ValueError(
        "Unrecognized app URL. Expected scan-history: "
        "https://app.endorlabs.com/t/{namespace}/scan-history/{scan_result_uuid} "
        "or project: https://app.endorlabs.com/t/{namespace}/projects/{project_uuid}/..."
    )


def date_window_from_days(*, days: int, end: datetime | None = None) -> tuple[str, str]:
    """Return (from_date, to_date) ISO strings for ListParameters, inclusive window."""
    if days < 0:
        raise ValueError("days must be non-negative")
    end_dt = (end or datetime.now(UTC)).astimezone(UTC)
    start_dt = end_dt - timedelta(days=days)
    return _dt_iso_z(start_dt), _dt_iso_z(end_dt)


def date_window_from_bounds(
    *,
    from_date: str | None,
    to_date: str | None,
    days: int | None,
    end: datetime | None = None,
) -> tuple[str, str]:
    """Resolve list window: explicit from/to wins; else last ``days`` (default 7)."""
    if from_date and to_date:
        return from_date, to_date
    if from_date or to_date:
        raise ValueError("Provide both --from-date and --to-date, or neither")
    d = days if days is not None else 7
    return date_window_from_days(days=d, end=end)


def _dt_iso_z(dt: datetime) -> str:
    return dt.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _as_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    return None


def _first_bool(*values: Any) -> bool | None:
    for value in values:
        parsed = _as_bool(value)
        if parsed is not None:
            return parsed
    return None


def _as_str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in cast("list[Any]", value):
        text = str(item).strip()
        if text:
            out.append(text)
    return out


def extract_scan_mode(scan_result: dict[str, Any]) -> dict[str, Any]:
    """Allowlisted scan-execution fields from ``spec.environment.config``.

    Values only — not a full config dump. Use this instead of inferring GitHub App
    vs CLI from checkout paths. ``endorctl_flags`` is reconstructed from booleans
    and ``exclude_path``; it is not a verbatim argv.
    """
    spec = nested_dict(scan_result, "spec")
    env = nested_dict(spec, "environment")
    config = nested_dict(env, "config")
    scan_cfg = nested_dict(config, "ScanConfig")
    run_by_system = extract_run_by_system(scan_result)
    if run_by_system is None:
        run_by_system = _as_bool(scan_cfg.get("RunBySystem"))
    path = dict_str(scan_cfg, "Path") or None
    exclude_path = _as_str_list(scan_cfg.get("ExcludePath"))
    quick_scan = _as_bool(scan_cfg.get("QuickScan"))
    use_local_repo_cache = _as_bool(scan_cfg.get("UseLocalCache"))
    as_default_branch = _as_bool(scan_cfg.get("AsDefaultBranch"))
    bypass_host_check = _first_bool(
        config.get("BypassHostCheck"), scan_cfg.get("BypassHostCheck")
    )
    verbose = _first_bool(config.get("Verbose"), scan_cfg.get("Verbose"))
    disable_private_package_analysis = _as_bool(
        scan_cfg.get("DisablePrivatePackageAnalysis")
    )
    use_scan_profile = _as_bool(scan_cfg.get("UseScanProfile"))
    python_virtual_env = dict_str(scan_cfg, "PythonVirtualEnv") or None
    python_global_site_packages = _as_bool(scan_cfg.get("PythonGlobalSitePackages"))
    toolchains = nested_dict(config, "ToolChainsConfig")
    docker_source = dict_str(toolchains, "DockerSource") or None
    docker_source_uuid = dict_str(toolchains, "DockerSourceUUID") or None
    flags: list[str] = []
    flag_values: tuple[tuple[bool | None, str], ...] = (
        (quick_scan, "--quick-scan"),
        (use_local_repo_cache, "--use-local-repo-cache"),
        (as_default_branch, "--as-default-branch"),
        (bypass_host_check, "--bypass-host-check"),
        (disable_private_package_analysis, "--disable-private-package-analysis"),
        (verbose, "--verbose"),
    )
    for enabled, flag in flag_values:
        if enabled is True:
            flags.append(flag)
    if path and path != ".":
        flags.append(f"--path={path}")
    flags.extend(f"--exclude-path={item}" for item in exclude_path)
    if python_virtual_env:
        flags.append(f"--python-virtual-env={python_virtual_env}")
    result: dict[str, Any] = {
        "command": dict_str(config, "Command") or None,
        "run_by_system": run_by_system,
        "scan_execution": scan_execution_label(run_by_system),
        "quick_scan": quick_scan,
        "use_local_repo_cache": use_local_repo_cache,
        "as_default_branch": as_default_branch,
        "bypass_host_check": bypass_host_check,
        "verbose": verbose,
        "disable_private_package_analysis": disable_private_package_analysis,
        "use_scan_profile": use_scan_profile,
        "python_virtual_env": python_virtual_env,
        "python_global_site_packages": python_global_site_packages,
        "enables": _as_str_list(scan_cfg.get("Enables")),
        "path": path,
        "exclude_path": exclude_path,
        "endorctl_flags": flags,
        "toolchains": {
            "docker_source": docker_source,
            "docker_source_uuid": docker_source_uuid or None,
        },
        "config_allowlist": {
            "UseScanProfile": use_scan_profile,
            "ToolChainsConfig.DockerSource": docker_source,
            "ToolChainsConfig.DockerSourceUUID": docker_source_uuid or None,
        },
    }
    return result


def summarize_environment_config(config: Any, *, max_keys: int = 80) -> dict[str, Any]:
    """Shape-only summary of spec.environment.config (no secret values)."""
    if not isinstance(config, dict):
        return {}
    config_dict = cast("dict[str, Any]", config)
    out: dict[str, Any] = {}
    for i, (k, v) in enumerate(config_dict.items()):
        if i >= max_keys:
            out["_truncated_keys"] = len(config_dict) - max_keys
            break
        if isinstance(v, dict):
            v_dict = cast("dict[str, Any]", v)
            out[str(k)] = {"kind": "object", "child_keys": list(v_dict.keys())[:40]}
        elif isinstance(v, list):
            out[str(k)] = {"kind": "array", "length": len(cast("list[Any]", v))}
        else:
            out[str(k)] = {"kind": "scalar"}
    return out


def _duration_seconds(start: str | None, end: str | None) -> float | None:
    if not start or not end:
        return None
    try:
        s = datetime.fromisoformat(start)
        e = datetime.fromisoformat(end)
        return (e - s).total_seconds()
    except (TypeError, ValueError):
        return None


def scan_result_extended_summary(scan_result: dict[str, Any]) -> dict[str, Any]:
    """Rich machine-readable summary for ScanResult triage (dict/API shape)."""
    spec = nested_dict(scan_result, "spec")
    meta = nested_dict(scan_result, "meta")
    stats = nested_dict(spec, "stats")
    env = nested_dict(spec, "environment")
    versions_raw = spec.get("versions")
    versions: list[Any] = (
        cast("list[Any]", versions_raw) if isinstance(versions_raw, list) else []
    )
    prov = spec.get("provisioning_result")
    prov_summary: dict[str, Any] | None = None
    if isinstance(prov, dict):
        from .profile_config import summarize_provisioned_toolchains

        prov_dict = cast("dict[str, Any]", prov)
        provisioned = summarize_provisioned_toolchains(scan_result)
        js = cast("dict[str, Any]", provisioned.get("javascript_tool_chain") or {})
        prov_summary = {
            "provisioning_result_uuid": prov_dict.get("provisioning_result_uuid"),
            "exit_code": prov_dict.get("exit_code"),
            "error": prov_dict.get("error"),
            "tool_chains_source": prov_dict.get("tool_chains_source")
            or provisioned.get("tool_chains_source"),
            "has_scan_profile": bool(prov_dict.get("scan_profile")),
            "javascript_toolchain_present": bool(js.get("present")),
            "javascript_rush_version_set": bool(js.get("rush_version")),
            "javascript_nodejs_version": js.get("nodejs_version"),
            "javascript_npm_package_names": js.get("npm_package_names") or [],
        }
    tools_raw = env.get("tools")
    tools: list[dict[str, Any]] = []
    if isinstance(tools_raw, list):
        for raw_tool in cast("list[Any]", tools_raw):
            if not isinstance(raw_tool, dict):
                continue
            tool_dict = cast("dict[str, Any]", raw_tool)
            tools.append(
                {
                    "name": tool_dict.get("name"),
                    "version": tool_dict.get("version"),
                }
            )
    logs_raw = spec.get("logs")
    log_lines: list[Any] = (
        cast("list[Any]", logs_raw) if isinstance(logs_raw, list) else []
    )
    log_line_count = len(log_lines)
    discovered: dict[str, Any] = (
        extract_discovered_manifests(log_lines)
        if log_lines
        else {
            "hit_count": 0,
            "path_count": 0,
            "paths": [],
            "languages": [],
            "analytics_walk_count": 0,
            "hits": [],
        }
    )
    mode = extract_scan_mode(scan_result)
    return {
        **scan_result_metrics(scan_result),
        "meta_parent_uuid": meta.get("parent_uuid"),
        "namespace": nested_str(scan_result, "tenant_meta", "namespace"),
        "start_time": spec.get("start_time"),
        "end_time": spec.get("end_time"),
        "duration_seconds": _duration_seconds(
            dict_str(spec, "start_time") or None,
            dict_str(spec, "end_time") or None,
        ),
        "type": spec.get("type"),
        "has_panic": spec.get("has_panic"),
        "languages_detected": spec.get("languages_detected"),
        "runtimes_ms": spec.get("runtimes"),
        "ecosystem_dep_counts": spec.get("ecosystem_dep_counts"),
        "ecosystem_pkg_counts": spec.get("ecosystem_pkg_counts"),
        "stats": stats,
        "environment": {
            "arch": env.get("arch"),
            "os": env.get("os"),
            "num_cpus": env.get("num_cpus"),
            "memory_bytes": env.get("memory"),
            "endorctl_version": env.get("endorctl_version"),
            "tools": tools,
            "config_summary": summarize_environment_config(env.get("config")),
        },
        "versions": versions,
        "provisioning_result_summary": prov_summary,
        "log_line_count": log_line_count,
        "discovered_manifests": discovered,
        "config_allowlist": mode.get("config_allowlist"),
        "toolchains": mode.get("toolchains"),
    }


def scan_result_metrics(scan_result: dict[str, Any]) -> dict[str, Any]:
    """Extract normalized metrics used for anomaly and diff analysis."""
    spec = nested_dict(scan_result, "spec")
    stats = nested_dict(spec, "stats")
    versions_raw = spec.get("versions")
    versions: list[Any] = (
        cast("list[Any]", versions_raw) if isinstance(versions_raw, list) else []
    )
    version = cast("dict[str, Any]", versions[0]) if versions else {}
    if versions and not isinstance(versions[0], dict):
        version = {}
    mode = extract_scan_mode(scan_result)
    return {
        "uuid": scan_result.get("uuid"),
        "status": spec.get("status"),
        "exit_code": spec.get("exit_code"),
        "create_time": nested_str(scan_result, "meta", "create_time"),
        "scan_success": stats.get("scan_success", 0),
        "scan_failures": stats.get("scan_failures", 0),
        "findings_critical": stats.get("findings_critical", 0),
        "findings_high": stats.get("findings_high", 0),
        "findings_medium": stats.get("findings_medium", 0),
        "findings_low": stats.get("findings_low", 0),
        "dependency_analysis_num_full": stats.get("dependency_analysis_num_full", 0),
        "dependency_analysis_num_approximate": stats.get(
            "dependency_analysis_num_approximate", 0
        ),
        "dependency_count_total": stats.get("dependency_count_total", 0),
        "endorctl_version": nested_str(spec, "environment", "endorctl_version"),
        "sha": version.get("sha"),
        "ref": version.get("ref"),
        "scan_execution": mode["scan_execution"],
        "run_by_system": mode["run_by_system"],
        "quick_scan": mode["quick_scan"],
        "use_local_repo_cache": mode["use_local_repo_cache"],
        "scan_mode": mode,
    }


def load_json(path: str | Path) -> Any:
    """Load JSON file from path string or Path."""
    file_path = Path(path)
    return json.loads(file_path.read_text(encoding="utf-8"))
