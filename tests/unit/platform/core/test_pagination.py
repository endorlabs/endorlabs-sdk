"""Test cases for automatic pagination functionality.

Tests the automatic pagination feature in BaseResourceOperations.list()
to ensure all pages are fetched correctly.

Refactored: TestPagination and TestListParametersSerialization use a plain
Mock client with get_all mocked — no real APIClient or credentials required.
TestGetAllPageIdPagination exercises the real APIClient.get_all generator with
client.get patched (no network).
"""

from unittest.mock import Mock, patch

import pytest
from pydantic import BaseModel, Field

from endorlabs.api_client import APIClient
from endorlabs.core.exceptions import ValidationError
from endorlabs.core.types import ListParameters
from endorlabs.operations import BaseResourceOperations
from endorlabs.operations.pagination import SORTED_PAGE_ID_REMEDIATION
from tests.conftest import TEST_MAX_PAGES, TEST_PAGE_SIZE


class TestPagination:
    """Test cases for automatic pagination functionality.

    BaseResourceOperations.list() delegates to client.get_all() for pagination.
    We mock get_all to return an iterator of raw dicts.
    """

    def _make_client_with_items(self, items: list[dict]) -> Mock:
        """Create a mock client whose get_all returns *items* as an iterator."""
        client = Mock()
        client.get_all = Mock(return_value=iter(items))
        return client

    def test_pagination_single_item(self) -> None:
        """Pagination with 1 item returns 1 model; get_all called once."""
        items = [{"uuid": "1", "meta": {"name": "item1"}}]
        client = self._make_client_with_items(items)

        ops = BaseResourceOperations(client, "test-resources", Mock)
        results = ops.list(
            "test.namespace",
            list_params=ListParameters(page_size=TEST_PAGE_SIZE),
            max_pages=TEST_MAX_PAGES,
        )

        assert len(results) == 1, f"Expected 1 item, got {len(results)}"
        assert results[0].uuid == "1"
        client.get_all.assert_called_once()

    def test_pagination_with_empty_response(self) -> None:
        """Test pagination with empty response (1 page, 0 count)."""
        client = self._make_client_with_items([])

        ops = BaseResourceOperations(client, "test-resources", Mock)
        results = ops.list(
            "test.namespace",
            list_params=ListParameters(page_size=TEST_PAGE_SIZE),
            max_pages=TEST_MAX_PAGES,
        )

        assert len(results) == 0, f"Expected 0 items, got {len(results)}"
        client.get_all.assert_called_once()

    def test_sort_params_serialize_sort_by_desc(self) -> None:
        """Sort params serialize to list_parameters.sort.path and sort.order (enum)."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        list_params = ListParameters(
            sort_by="meta.create_time",
            desc=True,
        )
        params = ops._build_params(list_params)
        assert params.get("list_parameters.sort.path") == "meta.create_time"
        assert params.get("list_parameters.sort.order") == "SORT_ENTRY_ORDER_DESC"

    def test_sort_params_serialize_sort_by_asc(self) -> None:
        """Sort params with desc=False emit SORT_ENTRY_ORDER_ASC."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        list_params = ListParameters(
            sort_by="meta.name",
            desc=False,
        )
        params = ops._build_params(list_params)
        assert params.get("list_parameters.sort.path") == "meta.name"
        assert params.get("list_parameters.sort.order") == "SORT_ENTRY_ORDER_ASC"


class TestListParametersSerialization:
    """Test that new ListParameters fields serialize to list_parameters.*."""

    def test_archive_list_all_serialize_as_booleans(self) -> None:
        """archive and list_all serialize to list_parameters.* as true/false."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        params = ops._build_params(ListParameters(archive=True, list_all=True))
        assert params.get("list_parameters.archive") == "true"
        assert params.get("list_parameters.list_all") == "true"

    def test_page_id_pr_uuid_serialize_as_ci_run_uuid(self) -> None:
        """pr_uuid is a deprecated alias; wire uses list_parameters.ci_run_uuid."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        params = ops._build_params(ListParameters(page_id="cursor-1", pr_uuid="pr-abc"))
        assert params.get("list_parameters.page_id") == "cursor-1"
        assert params.get("list_parameters.ci_run_uuid") == "pr-abc"
        assert params.get("list_parameters.pr_uuid") is None

    def test_ci_run_uuid_serializes(self) -> None:
        """Explicit ci_run_uuid maps to list_parameters.ci_run_uuid."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        params = ops._build_params(ListParameters(ci_run_uuid="run-xyz"))
        assert params.get("list_parameters.ci_run_uuid") == "run-xyz"

    def test_ci_run_uuid_preferred_over_pr_uuid_on_wire(self) -> None:
        """When both are set, wire uses ci_run_uuid (checked first in operations)."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        params = ops._build_params(
            ListParameters(ci_run_uuid="primary", pr_uuid="secondary")
        )
        assert params.get("list_parameters.ci_run_uuid") == "primary"

    def test_group_params_serialize(self) -> None:
        """group_by_time uses nested list_parameters.group_by_time.* wire keys."""
        client = Mock()
        ops = BaseResourceOperations(client, "test-resources", Mock)
        list_params = ListParameters(
            group_aggregation_paths=["meta.name", "spec.level"],
            group_by_time=True,
            group_by_time_interval="week",
            group_unique_count_paths=["x"],
        )
        params = ops._build_params(list_params)
        assert params.get("list_parameters.group_by_time.aggregation_paths") == (
            "meta.name,spec.level"
        )
        assert (
            params.get("list_parameters.group_by_time.interval")
            == "GROUP_BY_TIME_INTERVAL_WEEK"
        )
        assert params.get("list_parameters.group.unique_count_paths") == "x"
        assert "list_parameters.group.aggregation_paths" not in params
        assert "list_parameters.group_by_time_interval" not in params


class TestGetAllPageIdPagination:
    """Test get_all() uses page_id when API returns next_page_id.

    These tests create a real APIClient (api-key auth) but patch client.get
    so no network call is made.  This is needed because get_all is a generator
    method on the real APIClient that cannot be exercised through a Mock.
    """

    def test_get_all_uses_page_id_when_response_has_next_page_id(self) -> None:
        """When response has next_page_id only, next request uses page_id."""
        client = APIClient(auth_method="api-key", key="fake", secret="fake")
        try:
            page1 = {
                "list": {
                    "objects": [{"uuid": "a"}],
                    "response": {"next_page_id": "cursor-abc"},
                }
            }
            page2 = {
                "list": {"objects": [{"uuid": "b"}], "response": {}},
            }
            with patch.object(client, "get") as mock_get:
                mock_get.side_effect = [
                    Mock(json=Mock(return_value=page1)),
                    Mock(json=Mock(return_value=page2)),
                ]
                items = list(client.get_all("/v1/namespaces/ns/items", params={}))
            assert len(items) == 2
            assert items[0]["uuid"] == "a"
            assert items[1]["uuid"] == "b"
            assert mock_get.call_count == 2
            second_call_params = mock_get.call_args_list[1].kwargs.get("params", {})
            assert second_call_params.get("list_parameters.page_id") == "cursor-abc"
            assert "list_parameters.page_token" not in second_call_params
        finally:
            client.close()

    def test_get_all_uses_page_token_when_only_next_page_token(self) -> None:
        """When only next_page_token present, behavior unchanged (page_token used)."""
        client = APIClient(auth_method="api-key", key="fake", secret="fake")
        try:
            page1 = {
                "list": {
                    "objects": [{"uuid": "a"}],
                    "response": {"next_page_token": "tok123"},
                }
            }
            page2 = {"list": {"objects": [{"uuid": "b"}], "response": {}}}
            with patch.object(client, "get") as mock_get:
                mock_get.side_effect = [
                    Mock(json=Mock(return_value=page1)),
                    Mock(json=Mock(return_value=page2)),
                ]
                items = list(client.get_all("/v1/namespaces/ns/items", params={}))
            assert len(items) == 2
            assert mock_get.call_count == 2
            second_call_params = mock_get.call_args_list[1].kwargs.get("params", {})
            assert second_call_params.get("list_parameters.page_token") == "tok123"
            assert "list_parameters.page_id" not in second_call_params
        finally:
            client.close()

    def test_get_all_prefers_page_id_when_both_present(self) -> None:
        """When both next_page_id and next_page_token present, page_id wins."""
        client = APIClient(auth_method="api-key", key="fake", secret="fake")
        try:
            page1 = {
                "list": {
                    "objects": [{"uuid": "a"}],
                    "response": {
                        "next_page_id": "cursor-xyz",
                        "next_page_token": "tok456",
                    },
                }
            }
            page2 = {"list": {"objects": [{"uuid": "b"}], "response": {}}}
            with patch.object(client, "get") as mock_get:
                mock_get.side_effect = [
                    Mock(json=Mock(return_value=page1)),
                    Mock(json=Mock(return_value=page2)),
                ]
                items = list(client.get_all("/v1/namespaces/ns/items", params={}))
            assert len(items) == 2
            assert mock_get.call_count == 2
            second_call_params = mock_get.call_args_list[1].kwargs.get("params", {})
            assert second_call_params.get("list_parameters.page_id") == "cursor-xyz"
            assert "list_parameters.page_token" not in second_call_params
        finally:
            client.close()

    def test_get_all_rejects_page_id_followup_when_sort_present(self) -> None:
        """Sorted list + next_page_id must not issue a page_id follow-up."""
        client = APIClient(auth_method="api-key", key="fake", secret="fake")
        try:
            page1 = {
                "list": {
                    "objects": [{"uuid": "a"}],
                    "response": {"next_page_id": "cursor-sorted"},
                }
            }
            with patch.object(client, "get") as mock_get:
                mock_get.return_value = Mock(json=Mock(return_value=page1))
                with pytest.raises(ValidationError, match=SORTED_PAGE_ID_REMEDIATION):
                    list(
                        client.get_all(
                            "/v1/namespaces/ns/items",
                            params={
                                "list_parameters.sort.path": "meta.create_time",
                                "list_parameters.sort.order": "SORT_ENTRY_ORDER_DESC",
                            },
                        )
                    )
            assert mock_get.call_count == 1
            first_params = mock_get.call_args_list[0].kwargs.get("params", {})
            assert "list_parameters.page_id" not in first_params
        finally:
            client.close()


class TestListIter:
    """Test list_iter yields items without materializing full list."""

    def test_list_iter_yields_models_from_get_all(self) -> None:
        """list_iter yields one model per item from get_all; no full list."""

        class SimpleModel(BaseModel):
            uuid: str = Field(..., description="UUID")

        client = Mock()
        client.get_all = Mock(return_value=iter([{"uuid": "a"}, {"uuid": "b"}]))
        ops = BaseResourceOperations(client, "test-resources", SimpleModel)
        it = ops.list_iter("tenant.ns", None, max_pages=1)
        items = list(it)
        assert len(items) == 2
        assert items[0].uuid == "a"
        assert items[1].uuid == "b"
        client.get_all.assert_called_once()


class TestCount:
    """Test count() behavior and list parameter handling."""

    def test_count_does_not_mutate_caller_list_params(self) -> None:
        """count() should not change the caller-owned ListParameters instance."""
        client = Mock()
        response_payload = {"list": {"response": {"total": 3}}}
        client.get = Mock(return_value=Mock(json=Mock(return_value=response_payload)))
        ops = BaseResourceOperations(client, "test-resources", Mock)
        list_params = ListParameters(filter="meta.name==demo")
        assert list_params.count is None

        total = ops.count("tenant.ns", list_params=list_params)

        assert total == 3
        # Regression guard: count() must not mutate caller object.
        assert list_params.count is None

    def test_count_prefers_count_response_block(self) -> None:
        """count() reads count_response.count when present."""
        client = Mock()
        client.get = Mock(
            return_value=Mock(json=Mock(return_value={"count_response": {"count": 7}}))
        )
        ops = BaseResourceOperations(client, "test-resources", Mock)

        total = ops.count(
            "tenant.ns", list_params=ListParameters(filter="meta.name==x")
        )

        assert total == 7

    def test_count_rejects_malformed_objects(self) -> None:
        """Non-array list.objects must not become a silent zero."""
        from endorlabs.core.exceptions import ServerError

        client = Mock()
        client.get = Mock(
            return_value=Mock(
                json=Mock(return_value={"list": {"objects": {"uuid": "x"}}})
            )
        )
        ops = BaseResourceOperations(client, "test-resources", Mock)
        with pytest.raises(ServerError, match=r"list\.objects must be an array"):
            ops.count("tenant.ns")

    def test_count_rejects_nonempty_objects_without_total(self) -> None:
        """Non-empty objects without totals must not become a silent zero."""
        from endorlabs.core.exceptions import ServerError

        client = Mock()
        client.get = Mock(
            return_value=Mock(
                json=Mock(
                    return_value={"list": {"objects": [{"uuid": "a"}, {"uuid": "b"}]}}
                )
            )
        )
        ops = BaseResourceOperations(client, "test-resources", Mock)
        with pytest.raises(ServerError, match="non-empty"):
            ops.count("tenant.ns")

    def test_count_empty_objects_without_total_is_zero(self) -> None:
        client = Mock()
        client.get = Mock(
            return_value=Mock(json=Mock(return_value={"list": {"objects": []}}))
        )
        ops = BaseResourceOperations(client, "test-resources", Mock)
        assert ops.count("tenant.ns") == 0


class TestIterGroupPages:
    """Grouped pagination cursor guards."""

    def test_repeated_next_page_id_stops(self) -> None:
        client = Mock()
        page = {
            "group_response": {"groups": {"a": {"aggregation_count": {"count": 1}}}},
            "list": {"response": {"next_page_id": "cursor-1"}},
        }
        client.get = Mock(return_value=Mock(json=Mock(return_value=page)))
        ops = BaseResourceOperations(client, "test-resources", Mock)

        pages = list(ops.iter_group_pages("tenant.ns", max_pages=10))

        assert len(pages) == 2
        assert client.get.call_count == 2

    def test_max_pages_caps_group_loop(self) -> None:
        client = Mock()
        # Distinct cursors each call so only max_pages stops the loop.
        cursors = iter(["c1", "c2", "c3", "c4"])

        def _json() -> dict[str, object]:
            return {
                "group_response": {"groups": {}},
                "list": {"response": {"next_page_id": next(cursors)}},
            }

        client.get = Mock(return_value=Mock(json=_json))
        ops = BaseResourceOperations(client, "test-resources", Mock)

        pages = list(ops.iter_group_pages("tenant.ns", max_pages=2))
        assert len(pages) == 2
        assert client.get.call_count == 2
