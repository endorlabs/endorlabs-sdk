"""Project.get_by_name exact unique lookup."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

import endorlabs
from endorlabs.api_client import APIClient
from endorlabs.core.exceptions import AmbiguousError, NotFoundError
from endorlabs.operations.pagination import ResourcePage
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


def test_get_by_name_returns_unique_project() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    project = Mock(uuid="p1", meta=Mock(name="exact-name"))
    client.Project.list_pages = Mock(return_value=iter([_complete_page([project])]))
    got = client.Project.get_by_name("exact-name", namespace=TEST_NAMESPACE_DEFAULT)
    assert got is project
    kwargs = client.Project.list_pages.call_args.kwargs
    assert kwargs["traverse"] is False
    assert 'meta.name=="exact-name"' in kwargs["filter"]


def test_get_by_name_missing_raises() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    client.Project.list_pages = Mock(return_value=iter([_complete_page([])]))
    with pytest.raises(NotFoundError, match="No Project"):
        client.Project.get_by_name("missing", namespace=TEST_NAMESPACE_DEFAULT)


def test_get_by_name_ambiguous_raises() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    client.Project.list_pages = Mock(
        return_value=iter(
            [
                _complete_page(
                    [
                        Mock(uuid="p1", meta=Mock(name="dup")),
                        Mock(uuid="p2", meta=Mock(name="dup")),
                    ]
                )
            ]
        )
    )
    with pytest.raises(AmbiguousError, match="Multiple Projects"):
        client.Project.get_by_name("dup", namespace=TEST_NAMESPACE_DEFAULT)


def test_get_by_name_rejects_traverse_kwarg() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    with pytest.raises(TypeError, match="traverse"):
        client.Project.get_by_name("x", traverse=True)


def test_get_by_name_rejects_page_size() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    with pytest.raises(TypeError, match="page_size"):
        client.Project.get_by_name("x", page_size=1)


def test_get_by_name_rejects_unknown_completeness() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    project = Mock(uuid="p1", meta=Mock(name="exact-name"))
    unknown_page = ResourcePage(
        items=(project,),
        owner_namespace=TEST_NAMESPACE_DEFAULT,
        traverse=False,
        requested_page_size=None,
        page_index=0,
        next_cursor=None,
        stop_reason="cancelled",
        completeness="unknown",
        pages_fetched=1,
        items_fetched=1,
    )
    client.Project.list_pages = Mock(return_value=iter([unknown_page]))
    with pytest.raises(AmbiguousError, match="incomplete"):
        client.Project.get_by_name("exact-name", namespace=TEST_NAMESPACE_DEFAULT)
