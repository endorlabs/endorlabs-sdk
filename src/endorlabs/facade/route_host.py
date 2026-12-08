# pyright: reportUninitializedInstanceVariable=false
"""Private route host mixin for BaseFacade (generated accessor helpers)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING, Any, cast

from ..operations import BaseResourceOperations
from ..operations.routes import RouteExecutor, RouteResult, unwrap_route_list

if TYPE_CHECKING:
    from ..api_client import APIClient
    from ..core.filter import FilterExpression
    from ..operations.route_contract import RouteContract, RouteEdge


def _registry_attr_by_kind() -> dict[str, str]:
    from ..registry import RESOURCE_REGISTRY

    return {entry.model_class.__name__: entry.attr_name for entry in RESOURCE_REGISTRY}


class RouteHostMixin:
    """Route execution mixin for resource facades (private _execute_route API)."""

    if TYPE_CHECKING:
        _client: APIClient
        _default_namespace: str | None
        _route_contract: RouteContract | None
        _route_executor: RouteExecutor | None

    def _init_route_host(
        self,
        client: APIClient,
        default_namespace: str | None,
        *,
        route_contract: RouteContract | None = None,
    ) -> None:
        self._route_contract = route_contract
        self._route_executor = None
        self._client = client
        self._default_namespace = default_namespace

    def _route_table_for_kind(self, kind: str) -> tuple[RouteEdge, ...]:
        contract = self._route_contract
        if contract is None:
            return ()
        attr = _registry_attr_by_kind().get(kind, kind)
        return contract.edges_for_attr(attr)

    def _route_namespace(self, source: Any, edge: RouteEdge) -> str:
        executor = self._get_route_executor()
        return executor.resolve_namespace(source, edge.namespace_from)

    def _route_edge(self, edge_id: str) -> RouteEdge:
        contract = self._route_contract
        if contract is None:
            raise RuntimeError("Route contract not configured on this facade.")
        edge = contract.edge_by_id(edge_id)
        if edge is None:
            raise ValueError(f"Unknown route edge id: {edge_id!r}")
        return edge

    def _executor_for_edge(self, edge: RouteEdge) -> RouteExecutor:
        executor = self._get_route_executor()
        list_fn = None
        list_pages_fn = None
        entry = getattr(self, "_entry", None)
        if (
            edge.edge == "list_by_parent"
            and entry is not None
            and entry.attr_name == edge.to_kind
        ):
            if hasattr(self, "list"):
                list_fn = cast(
                    "Callable[..., Any]",
                    self.list,  # pyright: ignore[reportAttributeAccessIssue,reportUnknownMemberType]
                )
            if hasattr(self, "list_pages"):
                list_pages_fn = cast(
                    "Callable[..., Any]",
                    self.list_pages,  # pyright: ignore[reportAttributeAccessIssue,reportUnknownMemberType]
                )
        if list_fn is not None or list_pages_fn is not None:
            return RouteExecutor(
                default_namespace=self._default_namespace,
                ops_for_kind=executor.ops_for_kind,
                list_fn_for_parent=list_fn,
                list_pages_fn_for_parent=list_pages_fn,
            )
        return executor

    def _execute_route(
        self,
        edge_id: str,
        *,
        source: Any,
        **list_kwargs: Any,
    ) -> RouteResult[Any]:
        edge = self._route_edge(edge_id)
        executor = self._executor_for_edge(edge)
        return executor.execute(edge, source=source, **list_kwargs)

    def _execute_route_list(
        self,
        edge_id: str,
        *,
        source: Any,
        **list_kwargs: Any,
    ) -> list[Any]:
        """Execute a list-edge route and return rows (facade public boundary)."""
        return unwrap_route_list(
            self._execute_route(edge_id, source=source, **list_kwargs)
        )

    def _execute_route_pages(
        self,
        edge_id: str,
        *,
        source: Any,
        **list_kwargs: Any,
    ) -> Iterator[Any]:
        """Execute a list-edge route yielding typed ``ResourcePage`` values."""
        edge = self._route_edge(edge_id)
        executor = self._executor_for_edge(edge)
        return executor.execute_pages(edge, source=source, **list_kwargs)

    def _list_for_context_edge_id(self) -> str:
        from ..core.exceptions import RouteNotApplicableError

        entry = getattr(self, "_entry", None)
        if entry is None:
            raise RuntimeError("Route host missing registry entry.")
        contract = self._route_contract
        if contract is None:
            raise RuntimeError("Route contract not configured on this facade.")
        method_name = f"{entry.attr_name}.list_for_context"
        matches = [
            e
            for e in contract.edges
            if e.public_method == method_name and e.edge == "list_by_context_partition"
        ]
        if len(matches) == 0:
            raise RouteNotApplicableError(
                f"{entry.attr_name}.list_for_context is not a route-contract "
                "edge (no scan-plane partition for this kind)."
            )
        if len(matches) != 1:
            raise RuntimeError(
                f"Expected exactly one list_for_context edge for {entry.attr_name!r}, "
                f"found {len(matches)}."
            )
        return matches[0].id

    def list_for_context(
        self,
        source: Any,
        *,
        filter: str | FilterExpression | None = None,
        namespace: str | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        """List rows in the same scan plane as *source*.

        Filters on ``context.type`` and optional ``context.id``.
        For Finding specifically: to identify findings a scan recorded, use
        UUIDs in ``scan.spec.findings`` when populated; use this method to list
        findings in the same project/scan context (multiple executions can
        share that context). Raises ``RouteNotApplicableError`` when this kind
        has no ``list_by_context_partition`` route-contract edge.
        """
        edge_id = self._list_for_context_edge_id()
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        if namespace is not None:
            kwargs = {**kwargs, "namespace": namespace}
        return self._execute_route_list(edge_id, source=source, **kwargs)

    def list_pages_for_context(
        self,
        source: Any,
        *,
        filter: str | FilterExpression | None = None,
        namespace: str | None = None,
        **kwargs: Any,
    ) -> Iterator[Any]:
        """Yield ``ResourcePage`` values in the same scan plane as *source*.

        Raises ``RouteNotApplicableError`` when this kind has no
        ``list_by_context_partition`` route-contract edge.
        """
        edge_id = self._list_for_context_edge_id()
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        if namespace is not None:
            kwargs = {**kwargs, "namespace": namespace}
        return self._execute_route_pages(edge_id, source=source, **kwargs)

    def _get_route_executor(self) -> RouteExecutor:
        if self._route_executor is not None:
            return self._route_executor
        from ..registry import RESOURCE_REGISTRY

        ops_for_kind: dict[str, BaseResourceOperations[Any]] = {}
        for entry in RESOURCE_REGISTRY:
            kind = entry.model_class.__name__
            ops_for_kind[kind] = BaseResourceOperations(
                self._client, entry.resource_name, entry.model_class
            )
        self._route_executor = RouteExecutor(
            default_namespace=self._default_namespace,
            ops_for_kind=ops_for_kind,
        )
        return self._route_executor
