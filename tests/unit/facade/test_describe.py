"""Tests for ListableFacade.describe() live introspection."""

from __future__ import annotations

import inspect
from unittest.mock import Mock

import pytest

import endorlabs
from endorlabs.api_client import APIClient
from endorlabs.core.exceptions import ValidationError
from endorlabs.facade.description import list_params_from_signature
from endorlabs.registry import RESOURCE_REGISTRY


def test_finding_describe_has_identity_kwargs_and_routes() -> None:
    mock = Mock(spec=APIClient)
    client = endorlabs.Client(tenant="example-tenant", api_client=mock)
    desc = client.Finding.describe()
    assert desc.attr_name == "Finding"
    assert desc.resource_name == "findings"
    assert ("name", "meta.name") in desc.identity_kwargs
    assert "meta.name" in desc.filterable_fields
    assert "spec.project_uuid" in desc.filterable_fields
    assert "spec.level" in desc.filterable_fields
    assert "list_by_project" in desc.route_methods
    assert "list_pages_by_project" in desc.route_methods
    selection = dict(desc.route_selection)
    assert "list_by_project" in selection
    assert "list_for_context" in selection
    assert "project + scan context" in selection["list_for_context"]
    assert "to_dependency_metadata" in selection
    assert (
        "UUID" in selection["to_dependency_metadata"]
        or "uuid" in selection["to_dependency_metadata"].lower()
    )
    text = str(desc)
    assert "Finding (findings)" in text
    assert "name -> meta.name" in text
    assert "route selection:" in text
    assert "filter-enum-snippets.md" in text
    assert "FacadeDescription(" not in text
    assert mock.mock_calls == []


def test_scan_result_describe_includes_status_filter_path() -> None:
    client = endorlabs.Client(tenant="example-tenant", api_client=Mock(spec=APIClient))
    desc = client.ScanResult.describe()
    assert "spec.status" in desc.filterable_fields
    assert "filter-enum-snippets.md" in str(desc)


def test_describe_list_params_match_signature() -> None:
    client = endorlabs.Client(tenant="example-tenant", api_client=Mock(spec=APIClient))
    desc = client.Finding.describe()
    live = list_params_from_signature(type(client.Finding).list)
    assert tuple(p.name for p in desc.list_params) == tuple(p.name for p in live)
    sig = inspect.signature(type(client.Finding).list)
    for param_info in desc.list_params:
        assert param_info.name in sig.parameters


def test_all_registry_facades_describe_without_network() -> None:
    mock = Mock(spec=APIClient)
    client = endorlabs.Client(tenant="example-tenant", api_client=mock)
    for entry in RESOURCE_REGISTRY:
        facade = getattr(client, entry.attr_name)
        if not hasattr(facade, "describe"):
            continue  # custom facades (Query, CallGraphData) are not ListableFacade
        desc = facade.describe()
        assert desc.attr_name == entry.attr_name
        assert desc.resource_name == entry.resource_name
        assert str(desc)
    assert mock.mock_calls == []


def test_oss_facade_not_namespace_scoped() -> None:
    client = endorlabs.Client(tenant="example-tenant", api_client=Mock(spec=APIClient))
    desc = client.Vulnerability.describe()
    assert desc.scope == "oss"
    assert desc.namespace_scoped is False


@pytest.fixture
def clear_auth_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "ENDOR_TOKEN",
        "ENDOR_API_CREDENTIALS_KEY",
        "ENDOR_API_CREDENTIALS_SECRET",
        "ENDOR_NAMESPACE",
    ):
        monkeypatch.delenv(var, raising=False)


def test_client_describe_without_credentials(clear_auth_env: None) -> None:
    """Client() without credentials is enough for describe() (deferred auth)."""
    client = endorlabs.Client(tenant="example-tenant")
    desc = client.Finding.describe()
    assert desc.attr_name == "Finding"
    assert "list_by_project" in desc.route_methods


def test_describe_resource_without_client() -> None:
    from endorlabs.facade.description import describe_resource

    desc = describe_resource("Finding")
    assert desc.attr_name == "Finding"
    assert "list_by_project" in desc.route_methods
    assert "spec.project_uuid" in desc.filterable_fields


def test_describe_resource_unknown_raises() -> None:
    from endorlabs.facade.description import describe_resource

    with pytest.raises(ValueError, match="Unknown resource"):
        describe_resource("NotARealKind")


def test_describe_agent_hook_event_list_only() -> None:
    from endorlabs.facade.description import describe_resource

    desc = describe_resource("AgentHookEvent")
    assert "list" in desc.methods
    assert "get" not in desc.methods
    assert "create" not in desc.methods
    assert "update" not in desc.methods
    assert "delete" not in desc.methods


def test_client_api_without_credentials_raises(clear_auth_env: None) -> None:
    client = endorlabs.Client(tenant="example-tenant")
    with pytest.raises(ValidationError, match="ENDOR_TOKEN"):
        client.whoami()
