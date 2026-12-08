"""Parametrized list → get roundtrip integration harness.

Replaces per-resource boilerplate ``test_*_list`` / ``test_*_get`` functions
with a single registry-driven parametrized suite.  Resources that need unique
assertions (PATCH, CRUD, special namespaces, log-style pagination) retain
explicit tests in their own files.

Resources included here satisfy ALL of:
- Standard namespace scope via the ``endor_client`` fixture (tenant namespace).
- ``.list(max_pages=TEST_MAX_PAGES)`` returns a plain list (no log-style helpers).
- ``.get(item)`` performs a normal uuid roundtrip (no expected 403 / system scope).
- Non-empty inventory asserts uuid presence; empty inventory is an honest skip.

Excluded resources and why:
- AuditLog / FindingLog / AuthenticationLog — log-style bounded pagination.
- EndorLicense / PolicyTemplate              — get raises 403 (system-scoped).
- Installation                               — requires traverse=True root client.
- PackageLicense / Vulnerability / Malware   — OSS catalog namespace.
- ScanLogRequest / VectorStoreQuery          — create-only (no standard list/get).
"""

from __future__ import annotations

import pytest

from endorlabs.core.exceptions import NotFoundError, PermissionDeniedError
from tests.conftest import TEST_MAX_PAGES
from tests.integration.list_scope import project_scoped_list_kwargs

# ---------------------------------------------------------------------------
# Registry: resource kinds with standard list → get behaviour.
# Each entry is the PascalCase ``client.<Kind>`` attribute name.
# ---------------------------------------------------------------------------
_RESOURCE_KINDS: list[str] = [
    "APIKey",
    "AuthorizationPolicy",
    "CodeOwners",
    "Finding",
    "HuggingFaceOrganization",
    "Invitation",
    "LinterResult",
    "Metric",
    "Namespace",
    "NotificationTarget",
    "PackageManager",
    "PackageVersion",
    "Policy",
    "PRCommentConfig",
    "Project",
    "Repository",
    "RepositoryVersion",
    "ScanProfile",
    "ScanResult",
    "ScanWorkflow",
    "ScanWorkflowResult",
    "SemgrepRule",
    "SystemConfig",
    "VectorStore",
    "VersionUpgrade",
]


@pytest.mark.integration
@pytest.mark.parametrize("kind", _RESOURCE_KINDS)
def test_resource_list(kind: str, endor_client) -> None:
    """LIST returns models with uuids, or skips when inventory is empty."""
    facade = getattr(endor_client, kind)
    try:
        result = facade.list(
            **project_scoped_list_kwargs(endor_client),
            max_pages=TEST_MAX_PAGES,
        )
    except NotFoundError:
        pytest.skip("List returned 404 (namespace not accessible or resource absent)")
    except PermissionDeniedError:
        pytest.skip("List not permitted in this environment")
    assert isinstance(result, list)
    if not result:
        pytest.skip("No resources in scope (empty inventory)")
    for row in result:
        uuid = getattr(row, "uuid", None)
        assert uuid, f"{kind} list row missing uuid: {row!r}"


@pytest.mark.integration
@pytest.mark.parametrize("kind", _RESOURCE_KINDS)
def test_resource_get(kind: str, endor_client) -> None:
    """GET first item from LIST and verify uuid roundtrip."""
    facade = getattr(endor_client, kind)
    try:
        items = facade.list(
            **project_scoped_list_kwargs(endor_client),
            max_pages=TEST_MAX_PAGES,
        )
    except NotFoundError:
        pytest.skip("List returned 404 (namespace not accessible or resource absent)")
    except PermissionDeniedError:
        pytest.skip("List not permitted in this environment")
    if not items:
        pytest.skip("No resources in scope (empty inventory)")
    item = items[0]
    got = facade.get(item)
    assert got is not None
    assert got.uuid == item.uuid
