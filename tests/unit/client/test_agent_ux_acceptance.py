"""Acceptance-style fixtures for agent UX cardinality and selection."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

import endorlabs
from endorlabs.api_client import APIClient
from endorlabs.core.exceptions import AmbiguousError, NotFoundError
from endorlabs.operations.pagination import ResourcePage
from endorlabs.operations.routes import RouteResult
from tests.conftest import TEST_NAMESPACE_DEFAULT


def _complete_page(items: list[object]) -> ResourcePage[object]:
    return ResourcePage(
        items=tuple(items),
        owner_namespace=TEST_NAMESPACE_DEFAULT,
        traverse=False,
        requested_page_size=None,
        page_index=0,
        next_cursor=None,
        stop_reason="complete",
        completeness="complete",
        pages_fetched=1,
        items_fetched=len(items),
    )


def test_search_vs_get_by_name_two_similar_projects() -> None:
    """Substring discovery may return many; exact get_by_name requires uniqueness."""
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    a = Mock(uuid="a", meta=Mock(name="acme-api"))
    b = Mock(uuid="b", meta=Mock(name="acme-api-old"))
    client.Project.search_by_name = Mock(return_value=[a, b])
    found = client.Project.search_by_name("acme", namespace=TEST_NAMESPACE_DEFAULT)
    assert len(found) == 2

    client.Project.list_pages = Mock(
        return_value=iter(
            [_complete_page([a, Mock(uuid="a2", meta=Mock(name="acme-api"))])]
        )
    )
    with pytest.raises(AmbiguousError):
        client.Project.get_by_name("acme-api", namespace=TEST_NAMESPACE_DEFAULT)

    client.Project.list_pages = Mock(return_value=iter([_complete_page([])]))
    with pytest.raises(NotFoundError):
        client.Project.get_by_name("missing", namespace=TEST_NAMESPACE_DEFAULT)


def test_shared_context_vs_spec_findings_decision() -> None:
    """list_for_context is context-plane; spec.findings is scan-recorded UUIDs."""
    from types import SimpleNamespace

    scan = SimpleNamespace(
        uuid="scan-1",
        spec=SimpleNamespace(findings=["f-recorded"]),
        context=SimpleNamespace(type="CONTEXT_TYPE_MAIN", id="ctx-shared"),
    )
    assert scan.spec.findings == ["f-recorded"]
    # Context-plane listing is a separate decision (may include other executions).
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    client.Finding.list_for_context = Mock(
        return_value=[Mock(uuid="f-recorded"), Mock(uuid="f-other-exec")]
    )
    by_context = client.Finding.list_for_context(scan, max_pages=1)
    assert {row.uuid for row in by_context} == {"f-recorded", "f-other-exec"}


def test_dependency_candidates_exactly_one_vs_first() -> None:
    c1 = Mock(uuid="dm-1")
    c2 = Mock(uuid="dm-2")
    result = RouteResult(
        edge_used="finding.dependency_metadata.by_package",
        values=[c1, c2],
        warnings=["multiple package matches"],
    )
    assert result.first() is c1
    from endorlabs.core.exceptions import RouteNotApplicableError

    with pytest.raises(RouteNotApplicableError, match="warnings"):
        result.exactly_one()
