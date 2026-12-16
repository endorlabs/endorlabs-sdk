"""Unit tests for troubleshooting scan workflow helpers."""

from __future__ import annotations

from endorlabs.workflows.projects.discovery import duplicate_project_decision
from endorlabs.workflows.troubleshooting_scans.build_scan_pair import (
    _resolve_scan_uuid,
)
from endorlabs.workflows.troubleshooting_scans.common import (
    build_filename,
    date_window_from_bounds,
    extract_scan_mode,
    parse_app_scan_history_url,
    parse_endor_app_url,
    scan_result_extended_summary,
    scan_result_metrics,
    scanlog_entries_have_content,
    scanlog_line_has_content,
)
from endorlabs.workflows.troubleshooting_scans.diff_scans import compute_diff
from endorlabs.workflows.troubleshooting_scans.log_payload_extract import (
    diff_selected_toolchain_versions,
    extract_selected_toolchains,
    extract_underlying_errors,
    parse_toolchains_blob,
)
from endorlabs.workflows.troubleshooting_scans.select_anomalous_scans import (
    anomaly_score,
)


def test_build_filename_uses_required_segments() -> None:
    filename = build_filename(
        root_tenant_name="tenant.example.child",
        object_kind="scan_diff",
        object_uuid="abc123",
        purpose="report",
        extension=".json",
        timestamped=False,
    )
    assert filename.startswith("tenant.example.child__scan_diff__abc123__report")
    assert filename.endswith(".json")


def test_anomaly_score_detects_dependency_collapse() -> None:
    current = {
        "status": "STATUS_PARTIAL_SUCCESS",
        "scan_success": 0,
        "scan_failures": 6,
        "dependency_count_total": 0,
        "findings_critical": 0,
        "findings_high": 0,
        "findings_medium": 0,
        "findings_low": 0,
    }
    previous = {
        "status": "STATUS_PARTIAL_SUCCESS",
        "scan_success": 6,
        "scan_failures": 0,
        "dependency_count_total": 335,
        "findings_critical": 1,
        "findings_high": 2,
        "findings_medium": 3,
        "findings_low": 4,
    }
    score, reasons = anomaly_score(
        current=current,
        previous=previous,
        min_delta_findings=1,
        min_delta_deps=50,
    )
    assert score > 0
    assert "scan_success_drop_to_zero" in reasons
    assert any("dependency_count_total_delta" in reason for reason in reasons)


def test_parse_endor_app_url_project_findings() -> None:
    info = parse_endor_app_url(
        "https://app.endorlabs.com/t/acme.ns.child/projects/69e0a22709f675ea1fd80476"
        "/versions/default/findings?filter.values=%7B%7D"
    )
    assert info["kind"] == "project"
    assert info["project_uuid"] == "69e0a22709f675ea1fd80476"
    assert info["namespace"] == "acme.ns.child"


def test_parse_endor_app_url_scan_history() -> None:
    info = parse_endor_app_url(
        "https://app.endorlabs.com/t/acme.ns/scan-history/69e7d564f391c87dbcba85b2"
    )
    assert info["kind"] == "scan_history"
    assert info["namespace"] == "acme.ns"
    assert info["scan_result_uuid"] == "69e7d564f391c87dbcba85b2"


def test_parse_app_scan_history_url_strips_query() -> None:
    ns, su = parse_app_scan_history_url(
        "https://app.endorlabs.com/t/acme.team.child/scan-history/69e7d564f391c87dbcba85b2"
        "?return_to=%2Ffoo&resourceDetail=%7B%7D"
    )
    assert ns == "acme.team.child"
    assert su == "69e7d564f391c87dbcba85b2"


def test_date_window_explicit_bounds() -> None:
    fd, td = date_window_from_bounds(
        from_date="2025-01-01T00:00:00Z",
        to_date="2025-02-01T00:00:00Z",
        days=None,
    )
    assert fd.startswith("2025-01-01")
    assert td.startswith("2025-02-01")


def test_duplicate_project_decision_limits() -> None:
    ok, warns, err = duplicate_project_decision([{"uuid": "a"}], max_auto=3)
    assert ok
    assert err is None
    assert warns == []

    ok2, _warns2, err2 = duplicate_project_decision([1, 2, 3, 4], max_auto=3)
    assert not ok2
    assert err2 is not None
    assert "too_many" in err2

    ok3, warns3, err3 = duplicate_project_decision([1, 2], max_auto=3)
    assert ok3
    assert err3 is None
    assert warns3


def test_scan_result_extended_summary_minimal() -> None:
    raw = {
        "uuid": "sr1",
        "meta": {"parent_uuid": "p1", "create_time": "2025-01-01T00:00:00Z"},
        "tenant_meta": {"namespace": "example-tenant"},
        "spec": {
            "status": "STATUS_SUCCESS",
            "type": "TYPE_ALL_SCANS",
            "start_time": "2025-01-01T00:00:00Z",
            "end_time": "2025-01-01T01:00:00Z",
            "stats": {"dependency_count_total": 10, "call_graph_errors": 1},
            "environment": {
                "arch": "amd64",
                "os": "linux",
                "endorctl_version": "1.2.3",
                "num_cpus": 4,
                "memory": 8e9,
                "config": {"ScanConfig": {"Enables": ["git"]}},
            },
            "versions": [{"ref": "main", "sha": "abc"}],
        },
    }
    s = scan_result_extended_summary(raw)
    assert s["uuid"] == "sr1"
    assert s["dependency_count_total"] == 10
    assert s["environment"]["num_cpus"] == 4
    assert s["duration_seconds"] == 3600.0
    assert s["stats"]["call_graph_errors"] == 1
    assert "ScanConfig" in s["environment"]["config_summary"]
    assert s["scan_execution"] == "unknown"
    assert s["scan_mode"]["enables"] == ["git"]
    assert s["scan_mode"]["endorctl_flags"] == []


def test_extract_scan_mode_cli_quick_scan_and_local_cache() -> None:
    raw = {
        "uuid": "sr-cli",
        "spec": {
            "environment": {
                "config": {
                    "Command": "scan",
                    "RunBySystem": False,
                    "BypassHostCheck": True,
                    "Verbose": True,
                    "ScanConfig": {
                        "QuickScan": True,
                        "UseLocalCache": True,
                        "AsDefaultBranch": True,
                        "DisablePrivatePackageAnalysis": True,
                        "UseScanProfile": False,
                        "PythonVirtualEnv": "/src/venv/bin",
                        "PythonGlobalSitePackages": False,
                        "Enables": ["git", "analytics"],
                        "Path": ".",
                        "ExcludePath": ["target/**"],
                    },
                }
            }
        },
    }
    mode = extract_scan_mode(raw)
    assert mode["scan_execution"] == "CLI"
    assert mode["run_by_system"] is False
    assert mode["quick_scan"] is True
    assert mode["use_local_repo_cache"] is True
    assert mode["use_scan_profile"] is False
    assert mode["python_virtual_env"] == "/src/venv/bin"
    assert mode["python_global_site_packages"] is False
    assert mode["command"] == "scan"
    assert "--quick-scan" in mode["endorctl_flags"]
    assert "--use-local-repo-cache" in mode["endorctl_flags"]
    assert "--exclude-path=target/**" in mode["endorctl_flags"]
    assert "--python-virtual-env=/src/venv/bin" in mode["endorctl_flags"]
    assert "--dependencies" not in mode["endorctl_flags"]
    metrics = scan_result_metrics(raw)
    assert metrics["scan_execution"] == "CLI"
    assert metrics["quick_scan"] is True
    assert metrics["scan_mode"]["enables"] == ["git", "analytics"]
    assert metrics["scan_mode"]["python_virtual_env"] == "/src/venv/bin"


def test_extract_scan_mode_cloud_scan() -> None:
    raw = {
        "spec": {
            "environment": {
                "config": {
                    "Command": "scan",
                    "RunBySystem": True,
                    "ScanConfig": {"QuickScan": False, "UseScanProfile": False},
                    "ToolChainsConfig": {
                        "DockerSource": "auto-detect",
                        "DockerSourceUUID": "",
                    },
                }
            }
        }
    }
    mode = extract_scan_mode(raw)
    assert mode["scan_execution"] == "Cloud Scan"
    assert mode["run_by_system"] is True
    assert mode["quick_scan"] is False
    assert mode["use_scan_profile"] is False
    assert mode["toolchains"]["docker_source"] == "auto-detect"
    assert mode["config_allowlist"]["ToolChainsConfig.DockerSource"] == "auto-detect"
    assert "--quick-scan" not in mode["endorctl_flags"]


def test_extract_discovered_manifests_cross_ecosystem() -> None:
    from endorlabs.workflows.troubleshooting_scans.manifest_extract import (
        extract_discovered_manifests,
    )

    lines = [
        "2026-01-01T00:00:00Z [INFO] Discovering JavaScript dependency files ...",
        "2026-01-01T00:00:00Z [DEBUG] Found package.json file at: /tmp/endorctl/sha1-x/pkg/package.json",
        (
            "2026-01-01T00:00:00Z [INFO] Using lock file for "
            "'npm://example-pkg@1.0.0' at path '/tmp/endorctl/sha1-x/pkg/package-lock.json'"
        ),
        "2026-01-01T00:00:00Z [INFO] Discovering java dependency files ...",
        "2026-01-01T00:00:00Z [DEBUG] Found 2 'maven' manifest files",
        {
            "level": "LOG_LEVEL_DEBUG",
            "json_payload": {
                "msg": "Discovered maven manifests to scan",
                "poms": ["services/api/pom.xml", "services/worker/pom.xml"],
            },
        },
        "2026-01-01T00:00:00Z [INFO] Discovering python dependency files ...",
        "2026-01-01T00:00:00Z [DEBUG] Found requirements based package for requirements.txt",
        "2026-01-01T00:00:00Z [INFO] Discovering package versions",
        "2026-01-01T00:00:00Z [INFO] Discovering go dependency files ...",
    ]
    result = extract_discovered_manifests(lines)
    assert result["analytics_walk_count"] == 1
    assert "javascript" in result["languages"]
    assert "java" in result["languages"]
    assert "python" in result["languages"]
    assert "go" in result["languages"]
    assert "/tmp/endorctl/sha1-x/pkg/package.json" in result["paths"]
    assert "/tmp/endorctl/sha1-x/pkg/package-lock.json" in result["paths"]
    assert "services/api/pom.xml" in result["paths"]
    assert "requirements.txt" in result["paths"]
    kinds = {hit["kind"] for hit in result["hits"]}
    assert "language_walk" in kinds
    assert "manifest" in kinds
    assert "lockfile" in kinds
    assert "analytics_walk" in kinds


def test_select_latest_scan_pair_by_type_prefers_analytics_citation() -> None:
    from endorlabs.workflows.troubleshooting_scans.manifest_extract import (
        select_latest_scan_pair_by_type,
    )

    scans = [
        {
            "uuid": "full-old",
            "meta": {"create_time": "2026-01-01T00:00:00Z"},
            "spec": {"type": "TYPE_ALL_SCANS"},
        },
        {
            "uuid": "analytics-new",
            "meta": {"create_time": "2026-01-03T00:00:00Z"},
            "spec": {"type": "TYPE_ANALYTICS"},
        },
        {
            "uuid": "full-new",
            "meta": {"create_time": "2026-01-02T00:00:00Z"},
            "spec": {"type": "TYPE_ALL_SCANS"},
        },
        {
            "uuid": "analytics-check",
            "meta": {"create_time": "2026-01-01T12:00:00Z"},
            "spec": {"type": "TYPE_ANALYTICS_CHECK"},
        },
    ]
    pair = select_latest_scan_pair_by_type(scans)
    assert pair["analytics_uuid"] == "analytics-new"
    assert pair["full_sca_uuid"] == "full-new"
    assert pair["citation_priority"] == ["analytics", "full_sca"]


def test_extract_project_profile_refs_nullable() -> None:
    from endorlabs.workflows.troubleshooting_scans.manifest_extract import (
        extract_project_profile_refs,
    )

    refs = extract_project_profile_refs(
        {
            "uuid": "aaaaaaaaaaaaaaaaaaaaaaaa",
            "tenant_meta": {"namespace": "example-tenant.child"},
            "spec": {
                "scan_profile_uuid": None,
                "toolchain_profile_uuid": None,
            },
        }
    )
    assert refs["project_uuid"] == "aaaaaaaaaaaaaaaaaaaaaaaa"
    assert refs["namespace"] == "example-tenant.child"
    assert refs["scan_profile_uuid"] is None
    assert refs["toolchain_profile_uuid"] is None


def test_summarize_scan_profile_toolchain_presence() -> None:
    from endorlabs.workflows.troubleshooting_scans.profile_config import (
        summarize_provisioned_toolchains,
        summarize_scan_profile,
    )

    empty = summarize_scan_profile(
        {
            "uuid": "bbbbbbbbbbbbbbbbbbbbbbbb",
            "meta": {"name": "example-profile"},
            "tenant_meta": {"namespace": "example-tenant"},
            "spec": {
                "automated_scan_parameters": {
                    "additional_environment_variables": ["ENDOR_RUSH_ENABLED=true"],
                },
                "toolchain_profile": {},
            },
        }
    )
    assert empty["additional_environment_variables"] == ["ENDOR_RUSH_ENABLED=true"]
    assert empty["toolchain_profile_empty"] is True
    assert empty["checks"]["has_additional_environment_variables"] is True
    assert empty["checks"]["has_toolchain_configuration"] is False
    assert empty["checks"]["javascript_rush_version_set"] is False

    pinned = summarize_scan_profile(
        {
            "uuid": "cccccccccccccccccccccccc",
            "meta": {"name": "example-pinned"},
            "tenant_meta": {"namespace": "example-tenant"},
            "spec": {
                "automated_scan_parameters": {},
                "toolchain_profile": {
                    "os": {
                        "linux": {
                            "arch": {
                                "amd64": {
                                    "javascript_tool_chain": {
                                        "rush_version": {"name": {"value": "5.109.1"}},
                                        "nodejs_version": {
                                            "name": {"value": "22.23.4"}
                                        },
                                        "npm_packages": {
                                            "@microsoft/rush": {
                                                "name": {"value": "5.109.1"}
                                            }
                                        },
                                    }
                                }
                            }
                        }
                    }
                },
            },
        }
    )
    assert pinned["toolchain_profile_empty"] is False
    assert pinned["javascript_tool_chain"]["rush_version"] == "5.109.1"
    assert pinned["checks"]["javascript_rush_version_set"] is True
    assert "@microsoft/rush" in pinned["javascript_tool_chain"]["npm_package_names"]

    prov = summarize_provisioned_toolchains(
        {
            "spec": {
                "provisioning_result": {
                    "tool_chains": {
                        "javascript_tool_chain": {
                            "nodejs_version": {"name": "24.22.1"},
                            "rush_version": None,
                            "npm_packages": {"pnpm": {"name": "9.15.9"}},
                        }
                    }
                }
            }
        }
    )
    assert prov["checks"]["javascript_toolchain_present"] is True
    assert prov["checks"]["javascript_rush_version_set"] is False
    assert prov["javascript_tool_chain"]["nodejs_version"] == "24.22.1"
    assert "pnpm" in prov["javascript_tool_chain"]["npm_package_names"]


def test_fetch_project_scan_profiles_calls_get() -> None:
    from types import SimpleNamespace

    from endorlabs.workflows.troubleshooting_scans.profile_config import (
        fetch_project_scan_profiles,
    )

    class _FakeScanProfile:
        def get(self, uuid: str, namespace: str = ""):
            assert uuid == "dddddddddddddddddddddddd"
            assert namespace == "example-tenant"
            return {
                "uuid": uuid,
                "meta": {"name": "example-profile"},
                "tenant_meta": {"namespace": namespace},
                "spec": {
                    "automated_scan_parameters": {
                        "additional_environment_variables": ["FOO=bar"],
                    },
                    "toolchain_profile": {},
                },
            }

    client = SimpleNamespace(ScanProfile=_FakeScanProfile())
    warnings: list[str] = []
    bundle = fetch_project_scan_profiles(
        client,
        {
            "uuid": "aaaaaaaaaaaaaaaaaaaaaaaa",
            "tenant_meta": {"namespace": "example-tenant"},
            "spec": {"scan_profile_uuid": "dddddddddddddddddddddddd"},
        },
        warnings_out=warnings,
    )
    assert bundle["checks"]["scan_profile_fetched"] is True
    assert bundle["checks"]["has_additional_environment_variables"] is True
    assert bundle["checks"]["has_toolchain_configuration"] is False
    assert bundle["scan_profiles"][0]["name"] == "example-profile"
    assert warnings == []


def test_scan_result_extended_summary_includes_discovered_manifests() -> None:
    raw = {
        "uuid": "sr1",
        "tenant_meta": {"namespace": "example-tenant"},
        "meta": {"parent_uuid": "proj1", "create_time": "2026-01-01T00:00:00Z"},
        "spec": {
            "status": "STATUS_SUCCESS",
            "type": "TYPE_ALL_SCANS",
            "start_time": "2026-01-01T00:00:00Z",
            "end_time": "2026-01-01T01:00:00Z",
            "stats": {"dependency_count_total": 10, "call_graph_errors": 1},
            "environment": {
                "num_cpus": 4,
                "config": {
                    "ScanConfig": {"UseScanProfile": False, "Enables": ["git"]},
                    "ToolChainsConfig": {"DockerSource": "auto-detect"},
                },
            },
            "logs": [
                "2026-01-01T00:00:00Z [INFO] Discovering JavaScript dependency files ...",
                "2026-01-01T00:00:00Z [DEBUG] Found package.json file at: ./package.json",
            ],
            "versions": [],
        },
    }
    s = scan_result_extended_summary(raw)
    assert s["discovered_manifests"]["path_count"] == 1
    assert "./package.json" in s["discovered_manifests"]["paths"]
    assert s["toolchains"]["docker_source"] == "auto-detect"
    assert s["config_allowlist"]["UseScanProfile"] is False


def test_compute_diff_includes_quick_scan() -> None:
    primary = {
        "uuid": "a",
        "spec": {
            "status": "STATUS_PARTIAL_SUCCESS",
            "environment": {
                "config": {
                    "RunBySystem": False,
                    "ScanConfig": {"QuickScan": True, "UseLocalCache": True},
                }
            },
        },
    }
    secondary = {
        "uuid": "b",
        "spec": {
            "status": "STATUS_SUCCESS",
            "environment": {
                "config": {
                    "RunBySystem": True,
                    "ScanConfig": {"QuickScan": False, "UseLocalCache": False},
                }
            },
        },
    }
    diff = compute_diff(primary, secondary)
    assert diff["changes"]["scan_execution"]["primary"] == "CLI"
    assert diff["changes"]["scan_execution"]["secondary"] == "Cloud Scan"
    assert diff["changes"]["quick_scan"]["primary"] is True
    assert diff["changes"]["quick_scan"]["secondary"] is False
    assert diff["changes"]["use_local_repo_cache"]["primary"] is True


def test_scanlog_line_has_content_embedded_json() -> None:
    line = '{"level":"error","msg":"Unable to resolve dependencies","ts":1}'
    assert scanlog_line_has_content(line)


def test_scanlog_line_has_content_hollow_api_row() -> None:
    line = "2026-07-06 03:16:57.423892+00:00 [UNKNOWN] "
    assert not scanlog_line_has_content(line)


def test_scanlog_entries_have_content_mixed() -> None:
    entries = [
        "2026-07-06 03:16:57.423892+00:00 [UNKNOWN] ",
        '{"level":"error","msg":"checkout failed","ts":1}',
    ]
    assert scanlog_entries_have_content(entries)


def test_resolve_scan_uuid_from_url() -> None:
    url = (
        "https://app.endorlabs.com/t/acme.ns/scan-history/"
        "69e7d564f391c87dbcba85b2?return_to=%2Ffoo"
    )
    assert _resolve_scan_uuid(url=url, uuid=None, label="primary") == (
        "69e7d564f391c87dbcba85b2"
    )


def test_parse_toolchains_blob_golang_and_subkeys() -> None:
    blob = (
        'golang_tool_chain:{version:{name:{value:"1.24.6"} '
        "type:VERSION_TYPE_SEMVER}} "
        'java_tool_chain:{version:{name:{value:"17.0.12"} '
        "type:VERSION_TYPE_SEMVER} "
        'maven_version:{name:{value:"3.9.6"} type:VERSION_TYPE_SEMVER} '
        'gradle_version:{name:{value:"8.7"} type:VERSION_TYPE_SEMVER}}'
    )
    versions = parse_toolchains_blob(blob)
    assert versions["golang"] == "1.24.6"
    assert versions["java"] == "17.0.12"
    assert versions["maven"] == "3.9.6"
    assert versions["gradle"] == "8.7"


def test_extract_underlying_errors_resolution_and_command() -> None:
    messages = [
        {
            "timestamp": "2026-01-02T00:00:00Z",
            "level": "LOG_LEVEL_ERROR",
            "json_payload": {
                "code": "dependency-scanning-error",
                "msg": "failed to resolve dependencies",
                "package_name": "mvn://example.group:sample-artifact@1.0.0",
                "command": "mvn -q dependency:tree -f /workspace/example/pom.xml",
                "resolution_error": "Could not find artifact example.group:missing:jar:1.0.0",
                "stderr": "ERROR: Failed to execute goal",
                "caller": "dependency.scan",
            },
        },
        {
            "level": "LOG_LEVEL_ERROR",
            "json_payload": {"code": "dependency-scanning-error"},
        },
        {
            "level": "LOG_LEVEL_ERROR",
            "json_payload": {},
        },
    ]
    rows = extract_underlying_errors(messages)
    assert len(rows) == 1
    assert rows[0]["code"] == "dependency-scanning-error"
    assert "example.group:sample-artifact" in rows[0]["package_name"]
    assert "pom.xml" in rows[0]["command"]
    assert "Could not find artifact" in rows[0]["resolution_error"]
    assert rows[0]["stderr"].startswith("ERROR:")


def test_pair_toolchain_version_delta_golang() -> None:
    prev_messages = [
        {
            "json_payload": {
                "msg": "Endorctl toolchains selected",
                "toolchains": (
                    'golang_tool_chain:{version:{name:{value:"1.24.6"} '
                    "type:VERSION_TYPE_SEMVER}}"
                ),
            }
        }
    ]
    new_messages = [
        {
            "json_payload": {
                "msg": "Endorctl toolchains selected",
                "toolchains": (
                    'golang_tool_chain:{version:{name:{value:"1.27.1"} '
                    "type:VERSION_TYPE_SEMVER}}"
                ),
            }
        }
    ]
    prev = extract_selected_toolchains(prev_messages)
    new = extract_selected_toolchains(new_messages)
    assert prev["versions"]["golang"] == "1.24.6"
    assert new["versions"]["golang"] == "1.27.1"
    assert prev["source"] == "toolchains_selected_log"
    delta = diff_selected_toolchain_versions(prev, new)
    assert delta["changed"]["golang"] == {"prev": "1.24.6", "new": "1.27.1"}
