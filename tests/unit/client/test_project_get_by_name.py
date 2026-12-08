"""Project.get_by_name exact unique lookup."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

import endorlabs
from endorlabs.api_client import APIClient
from endorlabs.core.exceptions import AmbiguousError, NotFoundError
from tests.conftest import TEST_NAMESPACE_DEFAULT


def test_get_by_name_returns_unique_project() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    project = Mock(uuid="p1", meta=Mock(name="exact-name"))
    client.Project.list = Mock(return_value=[project])
    got = client.Project.get_by_name("exact-name", namespace=TEST_NAMESPACE_DEFAULT)
    assert got is project
    kwargs = client.Project.list.call_args.kwargs
    assert kwargs["traverse"] is False
    assert 'meta.name=="exact-name"' in kwargs["filter"]


def test_get_by_name_missing_raises() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    client.Project.list = Mock(return_value=[])
    with pytest.raises(NotFoundError, match="No Project"):
        client.Project.get_by_name("missing", namespace=TEST_NAMESPACE_DEFAULT)


def test_get_by_name_ambiguous_raises() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    client.Project.list = Mock(
        return_value=[
            Mock(uuid="p1", meta=Mock(name="dup")),
            Mock(uuid="p2", meta=Mock(name="dup")),
        ]
    )
    with pytest.raises(AmbiguousError, match="Multiple Projects"):
        client.Project.get_by_name("dup", namespace=TEST_NAMESPACE_DEFAULT)


def test_get_by_name_rejects_traverse_kwarg() -> None:
    client = endorlabs.Client(
        tenant=TEST_NAMESPACE_DEFAULT, api_client=Mock(spec=APIClient)
    )
    with pytest.raises(TypeError, match="traverse"):
        client.Project.get_by_name("x", traverse=True)
