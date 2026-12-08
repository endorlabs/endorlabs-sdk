"""Live integration tests for generated facade route accessors.

Layers:

- **Wiring** (default CI) — ``list_by_project`` / ``count`` scope rows to the
  source project without scan-plane probing.
- **Scan-plane routing** (``long``) — ``list_for_context`` resolves the correct
  scan partition and matches manual ``context_partition_filter`` (route contract).
- **Stitch** — ``to_*`` returns ``RouteResult`` with the expected edge and target
  uuid when a sample row exists.
"""

from __future__ import annotations

import pytest

from endorlabs.facade.context_partition import context_partition_filter
from endorlabs.operations.routes import RouteResult
from tests.conftest import TEST_MAX_PAGES
from tests.integration.client.conftest import (
    require_canonical_project,
    require_list_for_context_sample,
    require_scan_with_context,
    resource_has_rows_in_scope,
)
from tests.integration.client.helper_assertions import (
    CONTEXT_PARTITION_ANCHORS,
    assert_rows_have_field_value,
    assert_scan_context_partition,
    nested_attr,
)

# Kinds whose list rows reliably expose the same scan context partition on the wire.
CONTEXT_ON_ROW_KINDS = frozenset({"Finding", "FindingLog"})
SCAN_CONTEXT_LIST_METHODS: tuple[tuple[str, str], ...] = (
    ("scan.findings", "Finding"),
    ("scan.package_versions", "PackageVersion"),
    ("scan.dependency_metadata", "DependencyMetadata"),
    ("scan.repository_versions", "RepositoryVersion"),
    ("scan.finding_logs", "FindingLog"),
    ("scan.linter_results", "LinterResult"),
    ("scan.metrics", "Metric"),
    ("scan.package_licenses", "PackageLicense"),
    ("scan.scan_workflow_results", "ScanWorkflowResult"),
    ("scan.version_upgrades", "VersionUpgrade"),
)


@pytest.mark.integration
class TestRouteAPI:
    """Validate stitched routes on a live tenant (see module docstring for layers)."""

    @pytest.fixture(autouse=True)
    def setup_client(
        self, facade_client, facade_root_client, facade_oss_client
    ) -> None:
        self.client = facade_client
        self.root_client = facade_root_client
        self.oss_client = facade_oss_client

    @pytest.mark.long
    def test_linter_result_list_for_context_when_tenant_has_rows(self) -> None:
        """LinterResult exists in many tenants but not every scan plane — probe, do not skip blindly."""
        if not resource_has_rows_in_scope(
            self.client, "LinterResult", root_client=self.root_client
        ):
            pytest.skip("No LinterResult rows in tenant scope")
        _project, scan, rows = require_list_for_context_sample(
            self.client,
            "LinterResult",
            "scan.linter_results",
            root_client=self.root_client,
        )
        project_uuid = nested_attr(scan, "meta.parent_uuid")
        if project_uuid:
            assert_rows_have_field_value(
                rows,
                "spec.project_uuid",
                str(project_uuid),
            )

    @pytest.mark.long
    def test_package_license_list_for_context_skips_only_when_absent(self) -> None:
        """PackageLicense catalog rows live on the ``oss`` namespace path — probe it."""
        if not resource_has_rows_in_scope(
            self.client,
            "PackageLicense",
            root_client=self.root_client,
            oss_client=self.oss_client,
        ):
            pytest.skip(
                "No PackageLicense rows in tenant or oss scope; "
                "list_for_context scan-plane test not applicable"
            )
        _project, scan, rows = require_list_for_context_sample(
            self.client,
            "PackageLicense",
            "scan.package_licenses",
            root_client=self.root_client,
            oss_client=self.oss_client,
        )
        assert rows
        project_uuid = nested_attr(scan, "meta.parent_uuid")
        if project_uuid:
            assert_rows_have_field_value(
                rows,
                "spec.project_uuid",
                str(project_uuid),
            )

    def test_finding_list_by_project_scoped_to_source(self) -> None:
        """Wiring: list_by_project rows belong to the source project."""
        project = require_canonical_project(self.client)
        rows = self.client.Finding.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        assert isinstance(rows, list)
        if not rows:
            pytest.skip("No findings for project in bounded list")
        assert_rows_have_field_value(
            rows,
            "spec.project_uuid",
            project.uuid,
        )

    def test_scan_result_list_by_project_scoped_to_source(self) -> None:
        """Wiring: ScanResult list_by_project rows reference parent project."""
        project = require_canonical_project(self.client)
        rows = self.client.ScanResult.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        assert isinstance(rows, list)
        if not rows:
            pytest.skip("No scan results for project in bounded list")
        assert_rows_have_field_value(
            rows,
            "meta.parent_uuid",
            project.uuid,
        )

    def test_package_version_list_by_project_scoped_to_source(self) -> None:
        """Wiring: PackageVersion list_by_project rows reference source project."""
        project = require_canonical_project(self.client)
        rows = self.client.PackageVersion.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        assert isinstance(rows, list)
        if not rows:
            pytest.skip("No package versions for project in bounded list")
        assert_rows_have_field_value(
            rows,
            "spec.project_uuid",
            project.uuid,
        )

    @pytest.mark.long
    def test_finding_list_for_context_partition_integrity(self) -> None:
        _project, scan = require_scan_with_context(
            self.client, require_canonical_project(self.client)
        )
        rows = self.client.Finding.list_for_context(
            scan,
            max_pages=TEST_MAX_PAGES,
        )
        if not rows:
            pytest.skip("No findings on this scan plane in bounded list")
        assert_scan_context_partition(rows, scan)
        project_uuid = nested_attr(scan, "meta.parent_uuid")
        if project_uuid:
            assert_rows_have_field_value(
                rows,
                "spec.project_uuid",
                str(project_uuid),
            )

    @pytest.mark.long
    def test_finding_list_for_context_equivalent_to_manual_filter(self) -> None:
        project, scan = require_scan_with_context(
            self.client, require_canonical_project(self.client)
        )
        accessor_rows = self.client.Finding.list_for_context(
            scan,
            max_pages=TEST_MAX_PAGES,
        )
        manual_rows = self.client.Finding.list_by_project(
            project,
            filter=context_partition_filter(scan.context),
            max_pages=TEST_MAX_PAGES,
        )
        if not accessor_rows:
            pytest.skip("No findings on this scan plane in bounded list")
        accessor_ids = {nested_attr(r, "uuid") for r in accessor_rows}
        manual_ids = {nested_attr(r, "uuid") for r in manual_rows}
        assert accessor_ids
        assert accessor_ids.issubset(manual_ids)

    @pytest.mark.long
    @pytest.mark.parametrize(("edge_id", "list_method"), SCAN_CONTEXT_LIST_METHODS)
    def test_list_for_context_returns_intended_resources(
        self, edge_id: str, list_method: str
    ) -> None:
        _project, scan, rows = require_list_for_context_sample(
            self.client,
            list_method,
            edge_id,
            root_client=self.root_client,
            oss_client=self.oss_client,
        )
        assert rows, f"require_list_for_context_sample returned empty {list_method}"
        if list_method in CONTEXT_ON_ROW_KINDS:
            assert_scan_context_partition(rows, scan)
        anchor = CONTEXT_PARTITION_ANCHORS.get(list_method)
        if anchor is not None:
            row_field, scan_field = anchor
            expected = nested_attr(scan, scan_field)
            if expected:
                assert_rows_have_field_value(rows, row_field, str(expected))

    def test_finding_to_dependency_metadata_matches_target(self) -> None:
        """Stitch: to_dependency_metadata for a Finding whose target still exists.

        Intersect bounded project Finding and DependencyMetadata lists so the
        sample is an A→B pair that is live on the wire — not a random
        ``target_uuid`` that may be stale.
        """
        project = require_canonical_project(self.client)
        project_uuid = nested_attr(project, "uuid")
        findings = self.client.Finding.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        if not findings:
            pytest.skip("No findings for project")
        deps = self.client.DependencyMetadata.list(
            namespace=project.namespace,
            filter=f'spec.importer_data.project_uuid=="{project_uuid}"',
            max_pages=TEST_MAX_PAGES,
        )
        dm_uuids = {str(uuid) for row in deps if (uuid := nested_attr(row, "uuid"))}
        if not dm_uuids:
            pytest.skip("No DependencyMetadata rows for project in bounded list")
        target_finding = None
        target_uuid = None
        for row in findings:
            candidate = nested_attr(row, "spec.target_uuid")
            if candidate and str(candidate) in dm_uuids:
                target_finding = row
                target_uuid = str(candidate)
                break
        if target_finding is None or target_uuid is None:
            pytest.skip("No Finding↔DependencyMetadata pair in bounded project lists")
        result = self.client.Finding.to_dependency_metadata(target_finding)
        assert isinstance(result, RouteResult)
        assert result.edge_used.startswith("finding.dependency_metadata")
        if result.edge_used == "finding.dependency_metadata.get":
            assert result.value is not None
            assert nested_attr(result.value, "uuid") == target_uuid
        elif result.values:
            uuids = {nested_attr(row, "uuid") for row in result.values}
            assert target_uuid in uuids
        else:
            pytest.fail(
                "DependencyMetadata route returned empty RouteResult for a "
                "Finding whose target_uuid was present in the bounded DM list"
            )

    def test_scan_result_parent_returns_project(self) -> None:
        project = require_canonical_project(self.client)
        scans = self.client.ScanResult.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        if not scans:
            pytest.skip("No scan results for project")
        scan = scans[0]
        parent_uuid = nested_attr(scan, "meta.parent_uuid")
        if not parent_uuid:
            pytest.skip("Scan result has no meta.parent_uuid")
        parent = self.client.ScanResult.parent(scan)
        assert nested_attr(parent, "uuid") == parent_uuid

    def test_finding_count_matches_bounded_list(self) -> None:
        """Wiring: facade count is at least the bounded list row count."""
        project = require_canonical_project(self.client)
        ns = project.namespace
        if not ns:
            pytest.skip("Project has no namespace for count scope")
        rows = self.client.Finding.list_by_project(
            project,
            max_pages=TEST_MAX_PAGES,
        )
        total = self.client.Finding.count(
            namespace=ns,
            filter=f'spec.project_uuid=="{project.uuid}"',
        )
        assert total >= len(rows)
