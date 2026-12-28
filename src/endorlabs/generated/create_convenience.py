"""Generated create convenience field lists for build_create_payload helpers."""

from __future__ import annotations

A_I_SAST_CUSTOMER_CONTEXT_SPEC_FIELDS = (
    "context",
    "project_selector",
    "project_exceptions",
    "disable",
)
A_I_SAST_CUSTOMER_CONTEXT_SPEC_REQUIRED = ("context",)
A_I_SAST_CUSTOMER_CONTEXT_META_FIELDS = ()
A_I_SAST_CUSTOMER_CONTEXT_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

A_P_I_KEY_SPEC_FIELDS = ("permissions", "expiration_time")
A_P_I_KEY_SPEC_REQUIRED = ("permissions", "expiration_time")
A_P_I_KEY_META_FIELDS = ()
A_P_I_KEY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

AGENT_HOOK_EVENT_SPEC_FIELDS = (
    "session_id",
    "sub_session_id",
    "agent",
    "agent_version",
    "model",
    "repository",
    "cwd",
    "user",
    "device_id",
    "hook_event_category",
    "hook_event_name",
    "raw_hook_event_name",
    "permission_mode",
    "duration_msec",
    "error_message",
    "is_interrupted",
    "mcp_tool",
    "internal_tool",
    "cmd_line",
    "file",
    "session",
    "user_prompt",
    "policy_matches",
    "has_policy_violation",
    "identity",
    "os_user",
    "user_kind",
    "llm_judgments",
    "tool_sandbox",
    "no_sandbox_reason",
    "deny_source",
    "sandbox_confidence",
    "sandbox_override_requested",
    "command_risk_categories",
    "command_risk_findings",
    "sandbox_config_posture",
    "reported_sandbox_config",
    "tool_sandbox_basis",
    "captured_at",
    "device_id_source",
    "endorctl_version",
    "platform",
    "platform_arch",
)
AGENT_HOOK_EVENT_SPEC_REQUIRED = ()
AGENT_HOOK_EVENT_META_FIELDS = ()
AGENT_HOOK_EVENT_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

AGENT_HOOK_POLICY_DEFINITION_SPEC_FIELDS = ("policy",)
AGENT_HOOK_POLICY_DEFINITION_SPEC_REQUIRED = ()
AGENT_HOOK_POLICY_DEFINITION_META_FIELDS = ()
AGENT_HOOK_POLICY_DEFINITION_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

AGENT_HOOK_SETTINGS_SPEC_FIELDS = (
    "enforcement_mode",
    "cmd_categories",
    "fail_closed",
    "system_policy_defaults",
)
AGENT_HOOK_SETTINGS_SPEC_REQUIRED = ()
AGENT_HOOK_SETTINGS_META_FIELDS = ()
AGENT_HOOK_SETTINGS_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

ARTIFACT_SIGNATURE_SPEC_FIELDS = (
    "signature",
    "artifact_type",
    "artifact_digest",
    "artifact_name",
    "certificate",
    "timestamp",
    "simple_container_image",
    "revoked",
    "source_repository_ref",
    "provenance",
)
ARTIFACT_SIGNATURE_SPEC_REQUIRED = (
    "signature",
    "artifact_type",
    "artifact_digest",
    "artifact_name",
)
ARTIFACT_SIGNATURE_META_FIELDS = ()
ARTIFACT_SIGNATURE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

ASYNC_JOB_SPEC_FIELDS = ("sbom", "vex", "sbom_report", "vex_report")
ASYNC_JOB_SPEC_REQUIRED = ()
ASYNC_JOB_META_FIELDS = ()
ASYNC_JOB_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

AUDIT_LOG_SPEC_FIELDS = (
    "operation",
    "message_uuid",
    "message_kind",
    "payload",
    "error",
    "claims",
    "remote_address",
)
AUDIT_LOG_SPEC_REQUIRED = ("operation",)
AUDIT_LOG_META_FIELDS = ()
AUDIT_LOG_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

AUTHENTICATION_LOG_SPEC_FIELDS = (
    "success",
    "authorized_tenants",
    "error_message",
    "status",
    "claims",
    "remote_address",
    "uri",
)
AUTHENTICATION_LOG_SPEC_REQUIRED = ()
AUTHENTICATION_LOG_META_FIELDS = ()
AUTHENTICATION_LOG_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

AUTHORIZATION_POLICY_SPEC_FIELDS = (
    "clause",
    "target_namespaces",
    "propagate",
    "permissions",
    "expiration_time",
)
AUTHORIZATION_POLICY_SPEC_REQUIRED = (
    "clause",
    "target_namespaces",
    "propagate",
    "permissions",
)
AUTHORIZATION_POLICY_META_FIELDS = ()
AUTHORIZATION_POLICY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

CODE_OWNERS_SPEC_FIELDS = ("patterns", "version", "file_hash")
CODE_OWNERS_SPEC_REQUIRED = ()
CODE_OWNERS_META_FIELDS = ()
CODE_OWNERS_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

DEPENDENCY_METADATA_SPEC_FIELDS = ("dependency_data", "importer_data")
DEPENDENCY_METADATA_SPEC_REQUIRED = ()
DEPENDENCY_METADATA_META_FIELDS = ()
DEPENDENCY_METADATA_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

ENDOR_IGNORE_ENTRY_SPEC_FIELDS = (
    "ignore_params",
    "finding_name",
    "parent_name",
    "dependency_name",
    "vuln_id",
    "extra_key",
    "project_uuid",
)
ENDOR_IGNORE_ENTRY_SPEC_REQUIRED = ("ignore_params",)
ENDOR_IGNORE_ENTRY_META_FIELDS = ()
ENDOR_IGNORE_ENTRY_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

ENDOR_LICENSE_SPEC_FIELDS = (
    "target_namespace",
    "type",
    "read_access_until",
    "write_access_until",
    "bundle_info",
    "quota",
    "is_customer",
    "excluded_feature_types",
    "license_configurations",
    "salesforce_account_id",
    "scan_credit_grants",
    "credits_period_start",
)
ENDOR_LICENSE_SPEC_REQUIRED = ("target_namespace",)
ENDOR_LICENSE_META_FIELDS = ()
ENDOR_LICENSE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

FINDING_SPEC_FIELDS = (
    "project_uuid",
    "last_processed",
    "level",
    "summary",
    "finding_tags",
    "target_uuid",
    "extra_key",
    "dismiss",
    "remediation",
    "finding_metadata",
    "method",
    "target_dependency_package_name",
    "target_dependency_name",
    "target_dependency_version",
    "target_dependency_native_scope",
    "root_package_name",
    "explanation",
    "remediation_action",
    "source_code_version",
    "reachable_paths",
    "ecosystem",
    "finding_categories",
    "relationship",
    "latest_version",
    "dependency_file_paths",
    "approximation",
    "proposed_version",
    "exceptions",
    "actions",
    "fixing_upgrades",
    "fixing_patch",
    "code_owners",
    "location_urls",
    "call_graph_analysis_type",
    "snooze",
    "ignore",
)
FINDING_SPEC_REQUIRED = (
    "project_uuid",
    "last_processed",
    "level",
    "summary",
    "finding_tags",
    "target_uuid",
    "extra_key",
)
FINDING_META_FIELDS = ()
FINDING_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

FINDING_LOG_SPEC_FIELDS = (
    "finding_uuid",
    "finding_parent_kind",
    "finding_parent_uuid",
    "operation",
    "introduced_at",
    "method",
    "level",
    "finding_tags",
    "finding_categories",
    "resolved_at",
    "days_unresolved",
    "ecosystem",
    "target_uuid",
    "target_dependency_package_name",
    "approximation",
    "finding_parent_name",
    "snooze",
    "location",
    "vuln",
    "sast",
    "secret",
    "malware",
    "code_owners",
)
FINDING_LOG_SPEC_REQUIRED = (
    "finding_uuid",
    "finding_parent_kind",
    "finding_parent_uuid",
    "operation",
    "introduced_at",
    "method",
    "level",
    "finding_tags",
    "finding_categories",
)
FINDING_LOG_META_FIELDS = ()
FINDING_LOG_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

HUGGING_FACE_ORGANIZATION_SPEC_FIELDS = ("organization_name", "url", "model_names")
HUGGING_FACE_ORGANIZATION_SPEC_REQUIRED = ()
HUGGING_FACE_ORGANIZATION_META_FIELDS = ()
HUGGING_FACE_ORGANIZATION_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

IDENTITY_PROVIDER_SPEC_FIELDS = ("oidc_provider", "saml_provider")
IDENTITY_PROVIDER_SPEC_REQUIRED = ()
IDENTITY_PROVIDER_META_FIELDS = ()
IDENTITY_PROVIDER_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

IMPORTED_S_B_O_M_SPEC_FIELDS = (
    "kind",
    "cyclone_dx",
    "spdx",
    "cyclone_dx_bytes",
    "spdx_bytes",
)
IMPORTED_S_B_O_M_SPEC_REQUIRED = ("kind",)
IMPORTED_S_B_O_M_META_FIELDS = ()
IMPORTED_S_B_O_M_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta", "processing_status")

INSTALLATION_SPEC_FIELDS = (
    "public",
    "external_id",
    "suspended",
    "project_uuids",
    "login",
    "invalid",
    "enabled_features",
    "platform_source",
    "platform_type",
    "github_config",
    "azure_config",
    "gitlab_config",
    "bitbucket_config",
    "huggingface_config",
    "marked_for_deletion",
    "include_archived_repos",
    "installation_error_message",
    "scm_app_uuid",
    "cleanup_stale_namespaces",
    "exclude_project_regexes",
)
INSTALLATION_SPEC_REQUIRED = ()
INSTALLATION_META_FIELDS = ()
INSTALLATION_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "processing_status", "propagate")

INVITATION_SPEC_FIELDS = ("user_email",)
INVITATION_SPEC_REQUIRED = ("user_email",)
INVITATION_META_FIELDS = ()
INVITATION_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

LINTER_RESULT_SPEC_FIELDS = (
    "project_uuid",
    "origin",
    "level",
    "extra_key",
    "version",
    "sarif_result",
    "ai_result",
    "ecosystem",
    "semgrep",
    "secret",
    "aisast",
    "fingerprints",
    "fingerprint_count",
    "distribution_format",
    "ref",
    "storage_location",
    "suppressed",
    "linter_correctness_analyses",
    "endor_fingerprint",
    "crypto_assets",
    "package_version_uuid",
)
LINTER_RESULT_SPEC_REQUIRED = ("project_uuid", "origin", "level", "extra_key")
LINTER_RESULT_META_FIELDS = ()
LINTER_RESULT_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

MALWARE_SPEC_FIELDS = (
    "ecosystem",
    "package_name",
    "ranges",
    "version",
    "status",
    "pkg_release_date",
    "malware_detected_on",
    "advisory_published",
    "advisory_last_updated",
    "reasons",
    "purl",
    "summary",
    "contested",
    "contested_reason",
    "source",
    "aliases",
    "references",
    "upsert_key",
    "package_version",
    "additional_notes",
    "cwe_id",
    "deletion_exempt",
    "iocs",
    "raw",
)
MALWARE_SPEC_REQUIRED = ("ecosystem", "package_name")
MALWARE_META_FIELDS = ()
MALWARE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

MALWARE_EXPOSURE_SPEC_FIELDS = ("malware_uuid", "ecosystem", "malware_detected_on")
MALWARE_EXPOSURE_SPEC_REQUIRED = ("malware_uuid", "ecosystem")
MALWARE_EXPOSURE_META_FIELDS = ()
MALWARE_EXPOSURE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

MALWARE_EXPOSURE_QUERY_SPEC_FIELDS = (
    "malware_uuids",
    "filter",
    "traverse",
    "project_uuid",
)
MALWARE_EXPOSURE_QUERY_SPEC_REQUIRED = ()
MALWARE_EXPOSURE_QUERY_META_FIELDS = ("name",)
MALWARE_EXPOSURE_QUERY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

METRIC_SPEC_FIELDS = ("analytic", "project_uuid", "metric_values", "raw")
METRIC_SPEC_REQUIRED = ("analytic", "project_uuid", "metric_values")
METRIC_META_FIELDS = ()
METRIC_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

NAMESPACE_SPEC_FIELDS = ("managed",)
NAMESPACE_SPEC_REQUIRED = ()
NAMESPACE_META_FIELDS = ()
NAMESPACE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

NOTIFICATION_TARGET_SPEC_FIELDS = ("action", "custom_template")
NOTIFICATION_TARGET_SPEC_REQUIRED = ("action",)
NOTIFICATION_TARGET_META_FIELDS = ()
NOTIFICATION_TARGET_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

P_R_COMMENT_CONFIG_SPEC_FIELDS = ("template", "platform_type")
P_R_COMMENT_CONFIG_SPEC_REQUIRED = ("template",)
P_R_COMMENT_CONFIG_META_FIELDS = ()
P_R_COMMENT_CONFIG_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

PACKAGE_FIREWALL_LOG_SPEC_FIELDS = (
    "ecosystem",
    "package_name",
    "package_version",
    "request_type",
    "block_reason",
    "malware_uuid",
    "api_key_id",
    "remote_address",
    "request_uri",
    "blocked_at",
    "package_age_hours",
    "reason",
    "action",
    "package_license",
    "action_at",
    "cvss_severity_level",
    "cvss_vuln_uuid",
    "api_key_name",
    "user",
    "filtered_versions",
    "min_age_hours",
    "cvss_severity_threshold",
    "restricted_license",
    "configured_fail_closed",
    "failure_cause",
    "package_purl",
)
PACKAGE_FIREWALL_LOG_SPEC_REQUIRED = ("ecosystem", "package_name")
PACKAGE_FIREWALL_LOG_META_FIELDS = ()
PACKAGE_FIREWALL_LOG_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

PACKAGE_FIREWALL_POLICY_SPEC_FIELDS = (
    "min_age_hours",
    "min_age_action",
    "exceptions",
    "malware_action",
    "restricted_licenses",
    "restricted_license_action",
    "cvss_severity_threshold",
    "cvss_severity_action",
    "notification_rules",
    "fail_closed",
    "ecosystem_package_manager_uuid",
)
PACKAGE_FIREWALL_POLICY_SPEC_REQUIRED = ()
PACKAGE_FIREWALL_POLICY_META_FIELDS = ()
PACKAGE_FIREWALL_POLICY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

PACKAGE_LICENSE_SPEC_FIELDS = (
    "code_licenses",
    "package_manager_licenses",
    "copyrights",
    "declared_code_licenses",
    "license_text",
    "all_licenses",
    "project_uuid",
    "version",
)
PACKAGE_LICENSE_SPEC_REQUIRED = ()
PACKAGE_LICENSE_META_FIELDS = ()
PACKAGE_LICENSE_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

PACKAGE_MANAGER_SPEC_FIELDS = (
    "auth_provider",
    "npm",
    "mvn",
    "cargo",
    "pypi",
    "gem",
    "nuget",
    "packagist",
    "gradle",
    "cocoapod",
    "swift",
    "conan",
    "package_manager_status",
)
PACKAGE_MANAGER_SPEC_REQUIRED = ()
PACKAGE_MANAGER_META_FIELDS = ()
PACKAGE_MANAGER_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

PACKAGE_VERSION_SPEC_FIELDS = (
    "project_uuid",
    "source_code_reference",
    "release_timestamp",
    "unresolved_dependencies",
    "resolved_dependencies",
    "resolution_errors",
    "language",
    "relative_path",
    "container_metadata",
    "bazel_metadata",
    "code_owners",
    "call_graph_available",
    "precomputed_call_graph_state",
    "upstream_reference",
    "upstream_resolver_version",
)
PACKAGE_VERSION_SPEC_REQUIRED = ("project_uuid",)
PACKAGE_VERSION_META_FIELDS = ()
PACKAGE_VERSION_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta", "processing_status")

POLICY_SPEC_FIELDS = (
    "policy_type",
    "rule",
    "project_selector",
    "project_exceptions",
    "resource_kinds",
    "disable",
    "query_statements",
    "template_uuid",
    "template_values",
    "template_version",
    "template_parameters",
    "finding_level",
    "group_by_fields",
    "finding_categories",
    "admission",
    "finding",
    "notification",
    "exception",
)
POLICY_SPEC_REQUIRED = ("policy_type",)
POLICY_META_FIELDS = ()
POLICY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

POLICY_TEMPLATE_SPEC_FIELDS = (
    "rule",
    "query_statements",
    "policy_type",
    "version",
    "template_parameters",
    "resource_kinds",
    "default_enabled",
    "finding_level",
    "group_by_fields",
    "release_notes",
    "deprecated",
    "finding_categories",
    "admission",
    "finding",
)
POLICY_TEMPLATE_SPEC_REQUIRED = ("rule", "query_statements", "policy_type", "version")
POLICY_TEMPLATE_META_FIELDS = ()
POLICY_TEMPLATE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

PROJECT_SPEC_FIELDS = (
    "platform_source",
    "git",
    "unsupported",
    "sbom",
    "model",
    "toolchain_profile_uuid",
    "scan_profile_uuid",
    "is_archived",
    "scm_tags",
)
PROJECT_SPEC_REQUIRED = ("platform_source",)
PROJECT_META_FIELDS = ()
PROJECT_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "processing_status")

PROVISIONING_RESULT_SPEC_FIELDS = (
    "os",
    "arch",
    "exit_code",
    "project_url",
    "error",
    "languages_detected",
    "provisioning_config",
    "sandbox_config",
    "auto_detect_result",
    "tool_chains_source",
    "tool_chains",
    "automated_scan_parameters_source",
    "automated_scan_parameters_config",
    "scan_profile",
)
PROVISIONING_RESULT_SPEC_REQUIRED = ("os", "arch", "exit_code", "project_url")
PROVISIONING_RESULT_META_FIELDS = ()
PROVISIONING_RESULT_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

QUERY_SPEC_FIELDS = ("query_spec",)
QUERY_SPEC_REQUIRED = ()
QUERY_META_FIELDS = ()
QUERY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

QUERY_MALWARE_SPEC_FIELDS = (
    "package_version_name",
    "package_version_names",
    "package_names",
    "purls",
    "mask",
)
QUERY_MALWARE_SPEC_REQUIRED = ()
QUERY_MALWARE_META_FIELDS = ("name",)
QUERY_MALWARE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "response", "responses")

QUERY_SIMILAR_PACKAGES_SPEC_FIELDS = ("name", "edit_distance", "repo", "exact_match")
QUERY_SIMILAR_PACKAGES_SPEC_REQUIRED = ("name",)
QUERY_SIMILAR_PACKAGES_META_FIELDS = ()
QUERY_SIMILAR_PACKAGES_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

QUERY_VULNERABILITY_SPEC_FIELDS = (
    "package_version_name",
    "package_version_names",
    "vulnerability_name_query",
    "purls",
    "mask",
    "vulnerability_type",
)
QUERY_VULNERABILITY_SPEC_REQUIRED = ()
QUERY_VULNERABILITY_META_FIELDS = ("name",)
QUERY_VULNERABILITY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "response", "responses")

REPOSITORY_SPEC_FIELDS = (
    "platform_source",
    "http_clone_url",
    "default_branch",
    "external_id",
    "owner",
    "create_time",
    "update_time",
    "contributors",
    "commit_hashes",
    "languages",
    "tags",
    "branch_protections",
    "vulnerability_alerts_enabled",
    "org",
    "repository_license",
)
REPOSITORY_SPEC_REQUIRED = ("platform_source", "http_clone_url", "default_branch")
REPOSITORY_META_FIELDS = ()
REPOSITORY_PAYLOAD_TOP_LEVEL_FIELDS = ("ingested_object", "meta")

REPOSITORY_VERSION_SPEC_FIELDS = (
    "version",
    "last_commit_date",
    "allow_ref_as_pr_scan_base",
)
REPOSITORY_VERSION_SPEC_REQUIRED = ()
REPOSITORY_VERSION_META_FIELDS = ()
REPOSITORY_VERSION_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta", "scan_object")

S_B_O_M_EXPORT_SPEC_FIELDS = (
    "component_type",
    "kind",
    "format",
    "hide_private_components",
    "export_parameters",
    "include_test_dependencies",
)
S_B_O_M_EXPORT_SPEC_REQUIRED = ("component_type",)
S_B_O_M_EXPORT_META_FIELDS = ()
S_B_O_M_EXPORT_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

SAVED_QUERY_SPEC_FIELDS = ("query", "monitor", "query_type", "is_default")
SAVED_QUERY_SPEC_REQUIRED = ()
SAVED_QUERY_META_FIELDS = ()
SAVED_QUERY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

SCAN_LOG_REQUEST_SPEC_FIELDS = (
    "max_entries",
    "start_time",
    "newest_first",
    "admin_filter",
    "log_levels",
    "scan_request_uuid",
    "project_uuid",
    "installation_uuid",
    "onprem_scheduler_uuid",
    "scan_result_uuid",
    "execution_id",
    "admin_search",
    "end_time",
    "traverse",
)
SCAN_LOG_REQUEST_SPEC_REQUIRED = ("max_entries",)
SCAN_LOG_REQUEST_META_FIELDS = ()
SCAN_LOG_REQUEST_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

SCAN_PROFILE_SPEC_FIELDS = (
    "toolchain_profile",
    "automated_scan_parameters",
    "remediation_parameters",
    "is_default",
    "security_review_scanner_parameters",
    "exporter_parameters",
    "ai_sast_analysis_parameters",
)
SCAN_PROFILE_SPEC_REQUIRED = ()
SCAN_PROFILE_META_FIELDS = ()
SCAN_PROFILE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

SCAN_RESULT_SPEC_FIELDS = (
    "status",
    "type",
    "errors",
    "warnings",
    "infos",
    "start_time",
    "end_time",
    "stats",
    "refs",
    "environment",
    "has_panic",
    "exit_code",
    "logs",
    "policies_triggered",
    "warning_findings",
    "blocking_findings",
    "runtimes",
    "all_findings",
    "deleted_findings",
    "languages_detected",
    "exception_findings",
    "findings",
    "provisioning_result_uuid",
    "versions",
    "ecosystem_pkg_counts",
    "ecosystem_dep_counts",
    "components_executed",
    "deleted_package_versions",
    "ai_sast_cost",
    "provisioning_result",
)
SCAN_RESULT_SPEC_REQUIRED = ("status", "type")
SCAN_RESULT_META_FIELDS = ()
SCAN_RESULT_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

SCAN_WORKFLOW_SPEC_FIELDS = (
    "steps",
    "remediation_parameters",
    "automated_scan_parameters",
)
SCAN_WORKFLOW_SPEC_REQUIRED = ()
SCAN_WORKFLOW_META_FIELDS = ()
SCAN_WORKFLOW_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

SCAN_WORKFLOW_RESULT_SPEC_FIELDS = (
    "status",
    "start_time",
    "end_time",
    "execution_id",
    "workflow_results",
    "stats",
    "versions",
)
SCAN_WORKFLOW_RESULT_SPEC_REQUIRED = ("status",)
SCAN_WORKFLOW_RESULT_META_FIELDS = ()
SCAN_WORKFLOW_RESULT_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

SECRET_RULE_SPEC_FIELDS = (
    "description",
    "rule_id",
    "entropy",
    "secret_group",
    "regex",
    "path",
    "tags",
    "keywords",
    "allowlist",
    "disabled",
    "validation",
    "allowlists",
)
SECRET_RULE_SPEC_REQUIRED = ()
SECRET_RULE_META_FIELDS = ()
SECRET_RULE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

SEMGREP_RULE_SPEC_FIELDS = ("rule", "disabled", "yaml")
SEMGREP_RULE_SPEC_REQUIRED = ()
SEMGREP_RULE_META_FIELDS = ()
SEMGREP_RULE_PAYLOAD_TOP_LEVEL_FIELDS = ("disabled", "meta", "propagate")

SYSTEM_CONFIG_SPEC_FIELDS = (
    "policy",
    "logging",
    "analytics",
    "finding_prioritization",
    "artifactory",
    "sast",
    "cloud_deployment",
    "ai",
    "urgent_notification",
    "endor_ignore",
    "package_firewall",
)
SYSTEM_CONFIG_SPEC_REQUIRED = ()
SYSTEM_CONFIG_META_FIELDS = ()
SYSTEM_CONFIG_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

V_E_X_EXPORT_SPEC_FIELDS = (
    "component_type",
    "format",
    "kind",
    "export_parameters",
    "include_test_dependencies",
)
V_E_X_EXPORT_SPEC_REQUIRED = ("component_type",)
V_E_X_EXPORT_META_FIELDS = ("name",)
V_E_X_EXPORT_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

VECTOR_STORE_SPEC_FIELDS = (
    "embedding_provider",
    "embedding_model",
    "dimensions",
    "uniqueness_fields",
    "apply_uniqueness_index_changes",
    "search_index_fields",
)
VECTOR_STORE_SPEC_REQUIRED = ("embedding_provider", "embedding_model")
VECTOR_STORE_META_FIELDS = ()
VECTOR_STORE_PAYLOAD_TOP_LEVEL_FIELDS = ("meta", "propagate")

VECTOR_STORE_QUERY_SPEC_FIELDS = (
    "vector_store_uuid",
    "query",
    "metadata_filter",
    "query_embedding",
)
VECTOR_STORE_QUERY_SPEC_REQUIRED = ("vector_store_uuid", "query")
VECTOR_STORE_QUERY_META_FIELDS = ("name",)
VECTOR_STORE_QUERY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)

VERSION_UPGRADE_SPEC_FIELDS = (
    "project_uuid",
    "name",
    "upgrade_info",
    "configuration",
    "stats",
    "prioritized_upgrades",
    "all_upgrades",
    "finding_fixing_upgrades",
)
VERSION_UPGRADE_SPEC_REQUIRED = ("project_uuid", "name")
VERSION_UPGRADE_META_FIELDS = ()
VERSION_UPGRADE_PAYLOAD_TOP_LEVEL_FIELDS = ("context", "meta")

VULNERABILITY_SPEC_FIELDS = (
    "deepdive",
    "disputed",
    "additional_notes",
    "published",
    "modified",
    "withdrawn",
    "aliases",
    "related",
    "upstream",
    "cvss_v3_severity",
    "cvss_v4_severity",
    "credits",
    "database_specific",
    "summary",
    "affected",
    "references",
    "epss_score",
    "raw",
    "malicious",
    "additional_endor_notes",
)
VULNERABILITY_SPEC_REQUIRED = ()
VULNERABILITY_META_FIELDS = ()
VULNERABILITY_PAYLOAD_TOP_LEVEL_FIELDS = ("meta",)
