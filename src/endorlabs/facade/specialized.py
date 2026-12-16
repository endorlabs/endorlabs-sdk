"""Resource-specific facade subclasses and custom facades."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any, cast

from ..core.exceptions import RouteNotApplicableError
from ..utils.namespace import resolve_namespace_for_resource
from .runtime import ResourceRuntimeFacade

if TYPE_CHECKING:
    from ..api_client import APIClient
    from ..core.filter import FilterExpression
    from ..operations.routes import RouteResult


class ScanResultFacade(ResourceRuntimeFacade[Any]):
    """ScanResult facade with log-line fetch sugar."""

    def get_logs(
        self,
        scan_result: Any,
        *,
        namespace: str | None = None,
        max_entries: int = 100,
        log_levels: list[Any] | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        newest_first: bool | None = None,
    ) -> list[Any]:
        """Fetch log messages for a scan (ScanLogRequest API under the hood).

        Args:
            scan_result: ``ScanResult`` model or scan UUID string.
            namespace: Target namespace; defaults to scan resource namespace
                or client tenant.
            max_entries: Max log entries (default 100).
            log_levels: Filter by level (``ScanLogLevel``); None = all.
            start_time: Logs after (ISO 8601).
            end_time: Logs before (ISO 8601).
            newest_first: True = newest first; False/None = chronological.

        Returns:
            ``ScanLogRequestLogMessage`` list; empty if none match.
        """
        from ..resources.scan_log_request import get_scan_result_logs

        scan_uuid = getattr(scan_result, "uuid", None) or scan_result
        if not isinstance(scan_uuid, str) or not scan_uuid:
            raise ValueError("scan_result must be a ScanResult model or UUID string")
        if namespace is not None:
            ns = self._ns(namespace)
        elif hasattr(scan_result, "tenant_meta"):
            ns = self._ns(
                resolve_namespace_for_resource(scan_result, self._default_namespace)
            )
        else:
            ns = self._ns(None)
        result = get_scan_result_logs(
            self._client,
            ns,
            scan_uuid,
            max_entries=max_entries,
            log_levels=log_levels,
            start_time=start_time,
            end_time=end_time,
            newest_first=newest_first,
        )
        return result if result is not None else []

    def list_by_project(
        self,
        project: Any,
        *,
        namespace: str | None = None,
        limit: int = 0,
        status_filter: str | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        """List scan results for a project (accessor ``project.scan_results``).

        Preset for troubleshooting workflows: newest-first, ``max_pages=1`` by
        default, optional ``limit`` (maps to ``page_size``) and client-side
        ``status_filter``.
        """
        if namespace is not None:
            kwargs = {**kwargs, "namespace": namespace}
        if limit > 0 and "page_size" not in kwargs:
            kwargs = {**kwargs, "page_size": limit}
        if "sort_by" not in kwargs:
            kwargs = {**kwargs, "sort_by": "meta.create_time", "desc": True}
        if "max_pages" not in kwargs:
            kwargs = {**kwargs, "max_pages": 1}
        result = self._execute_route("project.scan_results", source=project, **kwargs)
        rows = result.values or []
        if status_filter:
            filtered: list[Any] = []
            for item in rows:
                spec = getattr(item, "spec", None)
                status = getattr(spec, "status", None) if spec is not None else None
                if status is None and isinstance(item, dict):
                    spec_raw = cast("dict[str, Any]", item).get("spec")
                    if isinstance(spec_raw, dict):
                        status = cast("dict[str, Any]", spec_raw).get("status")
                if str(status) == status_filter:
                    filtered.append(item)
            return filtered[:limit] if limit > 0 else filtered
        if limit > 0:
            return rows[:limit]
        return rows

    def list_pages_by_project(
        self,
        project: Any,
        *,
        namespace: str | None = None,
        **kwargs: Any,
    ) -> Iterator[Any]:
        """Yield ``ResourcePage`` values for a project's scan results.

        Same route as :meth:`list_by_project` without client-side
        ``status_filter`` / ``limit`` truncation — use ``max_pages`` /
        ``max_items`` / ``page_size`` for host budgets.
        """
        if namespace is not None:
            kwargs = {**kwargs, "namespace": namespace}
        if "sort_by" not in kwargs:
            kwargs = {**kwargs, "sort_by": "meta.create_time", "desc": True}
        return self._execute_route_pages(
            "project.scan_results", source=project, **kwargs
        )


class ProjectFacade(ResourceRuntimeFacade[Any]):
    """Project facade with search-by-name discovery."""

    def is_sbom(self, project: Any) -> bool:
        """Return whether *project* is an SBOM import row (``spec.sbom`` set)."""
        from ..resources.project import is_sbom_project_row

        return is_sbom_project_row(project)

    def is_app(self, project: Any) -> bool:
        """Return whether *project* was registered via an SCM app installation.

        Uses ``spec.git.external_installation_id``. For per-scan execution
        environment, see ScanResult ``spec.environment.config.RunBySystem``.
        """
        from ..resources.project import is_app_project_row

        return is_app_project_row(project)

    def is_cli(self, project: Any) -> bool:
        """Return whether *project* was registered for CLI scanning (no app id).

        Exclude SBOM rows with :meth:`is_sbom` before classifying inventory.
        """
        from ..resources.project import is_cli_project_row

        return is_cli_project_row(project)

    def search_by_name(
        self,
        query: str,
        *,
        namespace: str | None = None,
        traverse: bool = True,
        warnings_out: list[str] | None = None,
        **list_kwargs: Any,
    ) -> list[Any]:
        """Search projects by case-insensitive substring on ``meta.name`` or UUID.

        Returns a bounded ``list`` (not a single object). Use ``get(uuid)`` or
        ``get_by_name`` when selecting a write/rescan target; disambiguate when
        multiple rows match.
        """
        from .search import search_substring_on_fields

        return search_substring_on_fields(
            self,
            query=query,
            field_paths=("meta.name",),
            namespace=self._ns(namespace) if namespace is not None else None,
            traverse=traverse,
            warnings_out=warnings_out,
            uuid_also=True,
            **list_kwargs,
        )

    @staticmethod
    def _reject_get_by_name_truncation_kwargs(list_kwargs: dict[str, Any]) -> Any:
        """Reject pagination/traverse knobs that can hide a second match."""
        if "traverse" in list_kwargs:
            raise TypeError(
                "Project.get_by_name does not accept traverse=; "
                "exact lookup is always single-namespace."
            )
        for banned in ("page_size", "max_pages", "page_token", "page_id"):
            if banned in list_kwargs:
                raise TypeError(
                    f"Project.get_by_name does not accept {banned}=; "
                    "exact lookup paginates internally until exhausted or a "
                    "second match is found."
                )
        nested = list_kwargs.get("list_params")
        if nested is not None:
            for attr in ("page_size", "page_token", "page_id", "traverse"):
                if getattr(nested, attr, None) not in (None, False, 0):
                    raise TypeError(
                        "Project.get_by_name does not accept list_params with "
                        f"{attr}= set; exact lookup owns pagination and "
                        "namespace scope."
                    )
        return nested

    def _collect_get_by_name_matches(
        self,
        *,
        filter_expr: str,
        ns: str,
        list_kwargs: dict[str, Any],
        nested: Any,
    ) -> tuple[list[Any], bool]:
        """Paginate until exhausted, capped, or a second match appears."""
        matches: list[Any] = []
        unproven = False
        page_kwargs = {k: v for k, v in list_kwargs.items() if k != "list_params"}
        for page in self.list_pages(
            filter=filter_expr,
            namespace=ns,
            traverse=False,
            **page_kwargs,
            list_params=nested,
        ):
            matches.extend(list(page.items))
            if len(matches) > 1:
                break
            if page.completeness != "complete":
                # capped / unknown: cannot prove uniqueness from this page.
                unproven = True
                break
            if page.next_cursor is None:
                break
        return matches, unproven

    def get_by_name(
        self,
        name: str,
        *,
        namespace: str | None = None,
        **list_kwargs: Any,
    ) -> Any:
        """Return the unique Project with exact ``meta.name`` in one namespace.

        Uses ``traverse=False``. Raises ``NotFoundError`` when no row matches and
        ``AmbiguousError`` when more than one exact match exists. Prefer this (or
        ``get(uuid)``) over ``search_by_name(...)[0]`` for write targets.
        """
        from ..core.exceptions import AmbiguousError, NotFoundError

        nested = self._reject_get_by_name_truncation_kwargs(list_kwargs)
        ns = self._ns(namespace)
        escaped = name.replace("\\", "\\\\").replace('"', '\\"')
        matches, unproven = self._collect_get_by_name_matches(
            filter_expr=f'meta.name=="{escaped}"',
            ns=ns,
            list_kwargs=list_kwargs,
            nested=nested,
        )
        if unproven and len(matches) <= 1:
            raise AmbiguousError(
                f"Project.get_by_name could not prove uniqueness for "
                f"meta.name=={name!r} in namespace {ns!r} "
                f"(pagination incomplete).",
                operation="get_by_name",
                namespace=ns,
            )
        if not matches:
            raise NotFoundError(
                f"No Project with meta.name=={name!r} in namespace {ns!r}.",
                operation="get_by_name",
                namespace=ns,
            )
        if len(matches) > 1:
            raise AmbiguousError(
                f"Multiple Projects with meta.name=={name!r} in namespace {ns!r} "
                f"({len(matches)} matches); use get(uuid) or narrow the query.",
                operation="get_by_name",
                namespace=ns,
            )
        return matches[0]


class VectorStoreFacade(ResourceRuntimeFacade[Any]):
    """VectorStore facade with search-by-name discovery."""

    def search_by_name(
        self,
        query: str,
        *,
        namespace: str | None = None,
        traverse: bool = False,
        warnings_out: list[str] | None = None,
        **list_kwargs: Any,
    ) -> list[Any]:
        """Search vector stores by case-insensitive substring on ``meta.name``.

        Returns a bounded ``list`` (not a single object). Use ``get(uuid)`` when
        the UUID is known; disambiguate when multiple rows match.
        """
        from .search import search_substring_on_fields

        return search_substring_on_fields(
            self,
            query=query,
            field_paths=("meta.name",),
            namespace=self._ns(namespace) if namespace is not None else None,
            traverse=traverse,
            warnings_out=warnings_out,
            **list_kwargs,
        )


class AuthorizationPolicyFacade(ResourceRuntimeFacade[Any]):
    """AuthorizationPolicy facade with claim-aware search."""

    def search_by_claims(
        self,
        query: str,
        *,
        namespace: str | None = None,
        traverse: bool = True,
        warnings_out: list[str] | None = None,
        **list_kwargs: Any,
    ) -> list[Any]:
        """Search policies by name, clause text, and target namespace fields.

        Returns a bounded ``list`` (not a single object). Use ``get(uuid)`` when
        the UUID is known; disambiguate when multiple rows match.
        """
        from .search import search_policy_by_claims

        return search_policy_by_claims(
            self,
            query=query,
            namespace=self._ns(namespace) if namespace is not None else None,
            traverse=traverse,
            warnings_out=warnings_out,
            **list_kwargs,
        )


class VulnerabilityFacade(ResourceRuntimeFacade[Any]):
    """Vulnerability (OSS catalog) facade with alias search."""

    def search_by_vuln_alias(
        self,
        query: str,
        *,
        namespace: str | None = None,
        traverse: bool = False,
        warnings_out: list[str] | None = None,
        **list_kwargs: Any,
    ) -> list[Any]:
        """Search OSS vulnerabilities by alias or name substring.

        Returns a bounded ``list`` (not a single object). Use ``get(uuid)`` when
        the UUID is known; disambiguate when multiple rows match.
        """
        from .search import search_substring_on_fields

        return search_substring_on_fields(
            self,
            query=query,
            field_paths=("meta.name", "spec.aliases"),
            namespace=self._ns(namespace) if namespace is not None else None,
            traverse=traverse,
            warnings_out=warnings_out,
            uuid_also=True,
            **list_kwargs,
        )


class PackageVersionFacade(ResourceRuntimeFacade[Any]):
    """PackageVersion facade with generated relationship accessors."""

    def list_by_project(
        self,
        project: Any,
        *,
        filter: str | FilterExpression | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        """List package versions for a project (``project.package_versions``)."""
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        return self._execute_route_list(
            "project.package_versions", source=project, **kwargs
        )

    def list_pages_by_project(
        self,
        project: Any,
        *,
        filter: str | FilterExpression | None = None,
        **kwargs: Any,
    ) -> Iterator[Any]:
        """Yield ``ResourcePage`` package versions for a project."""
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        return self._execute_route_pages(
            "project.package_versions", source=project, **kwargs
        )


class FindingFacade(ResourceRuntimeFacade[Any]):
    """Finding facade with generated relationship accessors."""

    def list_by_project(
        self,
        project: Any,
        *,
        filter: str | FilterExpression | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        """List findings for a project (generated accessor ``project.findings``)."""
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        return self._execute_route_list("project.findings", source=project, **kwargs)

    def list_pages_by_project(
        self,
        project: Any,
        *,
        filter: str | FilterExpression | None = None,
        **kwargs: Any,
    ) -> Iterator[Any]:
        """Yield ``ResourcePage`` findings for a project."""
        if filter is not None:
            kwargs = {**kwargs, "filter": filter}
        return self._execute_route_pages("project.findings", source=project, **kwargs)

    def to_dependency_metadata(
        self,
        finding: Any,
        **kwargs: Any,
    ) -> RouteResult[Any]:
        """Resolve DependencyMetadata for a finding (accessors with fallback)."""
        spec = getattr(finding, "spec", None)
        target_uuid = getattr(spec, "target_uuid", None) if spec is not None else None
        if target_uuid:
            try:
                return self._execute_route(
                    "finding.dependency_metadata.get",
                    source=finding,
                    **kwargs,
                )
            except RouteNotApplicableError:
                pass
        return self._execute_route(
            "finding.dependency_metadata.by_package",
            source=finding,
            **kwargs,
        )


FACADE_CLASS_BY_ATTR: dict[str, type[ResourceRuntimeFacade[Any]]] = {
    "Project": ProjectFacade,
    "ScanResult": ScanResultFacade,
    "Finding": FindingFacade,
    "PackageVersion": PackageVersionFacade,
    "VectorStore": VectorStoreFacade,
    "AuthorizationPolicy": AuthorizationPolicyFacade,
    "Vulnerability": VulnerabilityFacade,
}


class CallGraphDataFacade:
    """Fetch and decode ``CallGraphData`` rows keyed by parent ``PackageVersion``.

    Supported decode sources: ``PackageVersion`` (``meta.parent_uuid``).
    Wire logic lives in ``resources.call_graph_data``; this facade names the
    API resource kind returned on the wire.
    """

    def __init__(self, client: APIClient, default_namespace: str | None) -> None:
        super().__init__()
        self._client = client
        self._default_namespace = default_namespace

    def decode(
        self,
        package_version: Any,
        *,
        namespace: str | None = None,
    ) -> Any:
        """Fetch and unpack call graph JSON for a ``PackageVersion``."""
        from ..resources.call_graph_data import get_call_graph_for_package_version

        return get_call_graph_for_package_version(
            self._client,
            package_version,
            namespace=namespace,
            decode=True,
        )

    def fetch(
        self,
        package_version: Any,
        *,
        namespace: str | None = None,
    ) -> Any:
        """Fetch raw ``CallGraphData`` wire JSON for a ``PackageVersion``."""
        from ..resources.call_graph_data import get_call_graph_for_package_version

        return get_call_graph_for_package_version(
            self._client,
            package_version,
            namespace=namespace,
            decode=False,
        )


class AgentTelemetryFacade:
    """Agents Hub / Agent Kit API call metering (``agent-telemetry``).

    Distinct from Coding Agent Governance Policy Violations
    (``AgentHookEvent`` / ``endor-log-export --source policy-violations``).
    Call rows are a tenant-safe projection and do not include request filters.
    """

    def __init__(self, client: APIClient, default_namespace: str | None) -> None:
        super().__init__()
        self._client = client
        self._default_namespace = default_namespace

    def activity(
        self,
        *,
        namespace: str | None = None,
        window_days: int | None = None,
    ) -> Any:
        """Return per-agent usage summary for the look-back window."""
        from ..resources.agent_telemetry import list_agent_activity

        return list_agent_activity(
            self._client,
            namespace=namespace,
            default_namespace=self._default_namespace,
            window_days=window_days,
        )

    def calls(
        self,
        agent_id: str,
        *,
        namespace: str | None = None,
        page_size: int | None = None,
        page_token: str | None = None,
        decision: str | None = None,
        operation: str | None = None,
    ) -> Any:
        """Return one page of recent calls for ``agent_id`` (newest first)."""
        from ..resources.agent_telemetry import list_agent_calls_page

        return list_agent_calls_page(
            self._client,
            agent_id,
            namespace=namespace,
            default_namespace=self._default_namespace,
            page_size=page_size,
            page_token=page_token,
            decision=decision,
            operation=operation,
        )

    def iter_calls(
        self,
        agent_id: str,
        *,
        namespace: str | None = None,
        page_size: int = 100,
        decision: str | None = None,
        operation: str | None = None,
        max_pages: int | None = None,
    ) -> Any:
        """Yield call rows across cursor pages until exhausted or ``max_pages``.

        The platform intentionally omits an exact total; history depth is capped.
        """
        from ..resources.agent_telemetry import list_agent_calls_page

        token: str | None = None
        pages = 0
        while True:
            if max_pages is not None and pages >= max_pages:
                break
            page = list_agent_calls_page(
                self._client,
                agent_id,
                namespace=namespace,
                default_namespace=self._default_namespace,
                page_size=page_size,
                page_token=token,
                decision=decision,
                operation=operation,
            )
            pages += 1
            batch = page.calls or []
            yield from batch
            token = page.next_page_token or None
            if not token or not batch:
                break


class QueryFacade:
    """Kind-agnostic Query graph join facade.

    **Default:** ``execute`` / ``at_namespace`` / ``create`` with any root kind
    via ``QuerySpec`` and ``QueryScope``.

    **Estate recipes:** ``Query.Project`` — validated project-sharded dashboard
    patterns (``count_pv``, ``collect_*``, ``discover``, ``validate_sample``).

    Time-bucket aggregation (FindingLog trends, log rollups): facade
    ``list_groups`` — not Query.
    """

    def __init__(self, client: APIClient, default_namespace: str | None) -> None:
        super().__init__()
        from ..registry import RESOURCE_REGISTRY

        entry = next(e for e in RESOURCE_REGISTRY if e.attr_name == "Query")
        self._inner: ResourceRuntimeFacade[Any] = ResourceRuntimeFacade(
            client,
            default_namespace,
            entry,
        )
        self._client = client
        self._default_namespace = default_namespace
        from ..query.project_facade import ProjectQueryFacade

        self.Project = ProjectQueryFacade(client, self)

    @property
    def default_namespace(self) -> str | None:
        """Client default namespace when the facade was constructed."""
        return self._default_namespace

    def create(self, *args: Any, **kwargs: Any) -> Any:
        """Create a Query resource (payload-only; same as registry facade)."""
        return self._inner.create(*args, **kwargs)

    def execute(
        self,
        spec: Any,
        scopes: list[Any],
        *,
        parse: Any,
        max_root_pages: int | None = None,
        name_prefix: str = "endor-query",
    ) -> dict[str, Any]:
        """Execute a graph join per ``QueryScope`` and merge parsed maps."""
        from ..query.execute import QueryExecutor

        return QueryExecutor(
            self,
            name_prefix=name_prefix,
            max_root_pages=max_root_pages,
        ).execute(spec, scopes=scopes, parse_page=parse)

    def at_namespace(
        self,
        spec: Any,
        namespace: str,
        *,
        parse: Any,
        merge: Any,
        max_pages: int | None = None,
        name_prefix: str = "endor-query",
    ) -> Any:
        """Execute one graph join at ``namespace`` with root list pagination."""
        from ..query.execute import QueryExecutor

        return QueryExecutor(
            self,
            name_prefix=name_prefix,
            max_root_pages=max_pages,
        ).run_at_namespace(
            spec,
            namespace=namespace,
            parse_page=parse,
            merge_pages=merge,
        )


class SupportedToolChainVersionFacade:
    """Platform toolchain download catalog (``supported-toolchain-versions``).

    Default owner namespace is ``system`` (privileged read). Tenant API keys
    often receive 403 — surface denial distinctly from an empty inventory.
    """

    def __init__(self, client: APIClient, default_namespace: str | None) -> None:
        super().__init__()
        self._client = client
        self._default_namespace = default_namespace

    def list(
        self,
        *,
        namespace: str | None = None,
        filter: str | None = None,
        max_pages: int | None = None,
        max_items: int | None = None,
    ) -> list[dict[str, Any]]:
        """List SupportedToolChainVersion rows as JSON dicts."""
        from ..resources.supported_toolchain import (
            DEFAULT_NAMESPACE,
            list_supported_toolchain_versions,
        )

        return list_supported_toolchain_versions(
            self._client,
            namespace=namespace or DEFAULT_NAMESPACE,
            filter_expr=filter,
            max_pages=max_pages,
            max_items=max_items,
        )

    def list_catalog(
        self,
        *,
        namespace: str | None = None,
        filter: str | None = None,
        max_pages: int | None = None,
        max_items: int | None = None,
    ) -> Any:
        """List toolchain rows with normalized choices and completeness."""
        from ..resources.supported_toolchain import (
            DEFAULT_NAMESPACE,
            list_supported_toolchain_catalog,
        )

        return list_supported_toolchain_catalog(
            self._client,
            namespace=namespace or DEFAULT_NAMESPACE,
            filter_expr=filter,
            max_pages=max_pages,
            max_items=max_items,
        )
