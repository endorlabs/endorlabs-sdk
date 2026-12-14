"""Live facade introspection for agents (no network)."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, override

# High-leverage MQL filter paths for common list/RCA flows (not full OpenAPI).
# Merged with identity kwargs from the registry; keep short.
TOP_FILTERABLE_SPEC_PATHS: dict[str, tuple[str, ...]] = {
    "Finding": (
        "spec.project_uuid",
        "spec.level",
        "spec.finding_categories",
        "spec.finding_tags",
        "spec.source_code_version.ref",
        "context.type",
    ),
    "ScanResult": (
        "spec.status",
        "meta.parent_uuid",
        "spec.environment.type",
        "context.type",
    ),
    "PackageVersion": (
        "spec.project_uuid",
        "meta.name",
        "context.type",
    ),
    "DependencyMetadata": (
        "spec.project_uuid",
        "meta.name",
        "spec.dependency_data.direct",
        "spec.dependency_data.namespace",
    ),
    "FindingLog": (
        "spec.project_uuid",
        "spec.level",
        "spec.finding_categories",
        "context.type",
    ),
    "MalwareExposure": (
        "spec.project_uuid",
        "meta.name",
    ),
    "PackageFirewallLog": (
        "spec.ecosystem",
        "spec.action",
    ),
    "AuthenticationLog": (
        "spec.request.user_email",
        "spec.request.requested_namespace",
    ),
    "Project": (
        "meta.name",
        "spec.platform_source",
    ),
    "RepositoryVersion": (
        "meta.name",
        "spec.version.ref",
    ),
}

FILTER_ENUM_SNIPPETS_RELPATH = "reference/filter-enum-snippets.md"


@dataclass(frozen=True)
class ParamInfo:
    """One named parameter from a live method signature."""

    name: str
    type_str: str
    default: str | None


@dataclass(frozen=True)
class FacadeDescription:
    """Compact runtime description of a resource facade."""

    attr_name: str
    resource_name: str
    methods: tuple[str, ...]
    list_params: tuple[ParamInfo, ...]
    identity_kwargs: tuple[tuple[str, str], ...]
    filterable_fields: tuple[str, ...]
    route_methods: tuple[str, ...]
    route_selection: tuple[tuple[str, str], ...]
    scope: str | None
    namespace_scoped: bool

    @override
    def __str__(self) -> str:
        """Human-readable map (prefer ``print(facade.describe())`` over repr)."""
        return _format_facade_description(self)


def _annotation_str(annotation: Any) -> str:
    if annotation is inspect.Parameter.empty:
        return "Any"
    if isinstance(annotation, str):
        return annotation
    return getattr(annotation, "__name__", str(annotation).replace("typing.", ""))


def _default_str(default: Any) -> str | None:
    if default is inspect.Parameter.empty:
        return None
    return repr(default)


def list_params_from_signature(method: Any) -> tuple[ParamInfo, ...]:
    """Named parameters of ``list`` (excluding ``self`` and ``**kwargs``)."""
    params: list[ParamInfo] = []
    for name, param in inspect.signature(method).parameters.items():
        if name == "self":
            continue
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            continue
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            continue
        params.append(
            ParamInfo(
                name=name,
                type_str=_annotation_str(param.annotation),
                default=_default_str(param.default),
            )
        )
    return tuple(params)


def _format_facade_description(d: FacadeDescription) -> str:
    scope_label = d.scope if d.scope is not None else "tenant"
    ns = "yes" if d.namespace_scoped else "no"
    lines = [
        f"{d.attr_name} ({d.resource_name})  scope={scope_label}  "
        f"namespace_scoped={ns}",
    ]
    methods = d.methods
    if len(methods) > 16:
        shown = ", ".join(methods[:16])
        lines.append(f"methods: {shown}, ... (+{len(methods) - 16} more)")
    else:
        lines.append(f"methods: {', '.join(methods)}")

    param_bits: list[str] = []
    for p in d.list_params:
        bit = f"{p.name}: {p.type_str}"
        if p.default is not None:
            bit += f" = {p.default}"
        param_bits.append(bit)
    lines.append(f"list(): {', '.join(param_bits)}")
    if d.identity_kwargs:
        kw = ", ".join(f"{k} -> {v}" for k, v in d.identity_kwargs)
        lines.append(f"identity_kwargs: {kw}")
    else:
        lines.append("identity_kwargs: (none)")
    if d.filterable_fields:
        lines.append(f"filterable: {', '.join(d.filterable_fields)}")
    if d.route_methods:
        lines.append(f"routes: {', '.join(d.route_methods)}")
    if d.route_selection:
        lines.append("route selection:")
        for method, basis in d.route_selection:
            lines.append(f"  - {method}: {basis}")
    lines.append(
        f"filter enums: {FILTER_ENUM_SNIPPETS_RELPATH} "
        "(wheel agent_knowledge_dir() / materialized sdk/)"
    )
    return "\n".join(lines)


def _selection_basis_for_edge(edge: Any) -> str:
    """Human-readable selection basis for a route-contract edge."""
    kind = getattr(edge, "edge", None) or getattr(edge, "kind", "")
    kind_s = str(kind)
    filter_field = getattr(edge, "filter_field", None)
    if kind_s == "list_by_context_partition":
        return "project + scan context (context.type / context.id)"
    if kind_s == "list_by_uuid_field":
        field = filter_field or "uuid field"
        return f"source uuid via {field}"
    if kind_s == "list_by_parent":
        return "source as meta.parent_uuid"
    if kind_s == "get_by_uuid":
        return "target UUID get (single resource)"
    if kind_s == "list_by_attribute":
        target = getattr(edge, "target_filter_field", None)
        field = filter_field or target or "attribute"
        return f"package/attribute match candidates via {field}"
    if filter_field:
        return f"{kind_s} via {filter_field}"
    return kind_s or "route-contract edge"


def _route_list_method_names(attr_name: str, route_contract: Any) -> set[str]:
    """Public list-shaped route method names for *attr_name* (no page twins)."""
    names: set[str] = set()
    if route_contract is None:
        return names
    for edge in route_contract.edges_for_attr(attr_name):
        if not edge.public_method:
            continue
        method = (
            edge.public_method.split(".", 1)[1]
            if "." in edge.public_method
            else edge.public_method
        )
        names.add(method)
    return names


def _route_selection_pairs(
    attr_name: str, route_contract: Any
) -> tuple[tuple[str, str], ...]:
    """``(method, selection_basis)`` pairs for relationship accessors."""
    if route_contract is None:
        return ()
    by_method: dict[str, list[str]] = {}
    for edge in route_contract.edges_for_attr(attr_name):
        if not edge.public_method:
            continue
        method = (
            edge.public_method.split(".", 1)[1]
            if "." in edge.public_method
            else edge.public_method
        )
        by_method.setdefault(method, []).append(_selection_basis_for_edge(edge))
    pairs: list[tuple[str, str]] = []
    for method in sorted(by_method):
        bases = by_method[method]
        # Multiple edges sharing a method (e.g. to_dependency_metadata) → join.
        pairs.append((method, " | ".join(dict.fromkeys(bases))))
    return tuple(pairs)


def _page_twin_name(list_method: str) -> str | None:
    """Map ``list_by_project`` / ``list_for_context`` to their ``list_pages_*`` twin."""
    if list_method == "list_by_project":
        return "list_pages_by_project"
    if list_method == "list_for_context":
        return "list_pages_for_context"
    return None


def build_facade_description(
    *,
    attr_name: str,
    resource_name: str,
    facade_type: type[Any],
    filter_kwarg_map: dict[str, str],
    scope: str | None,
    route_contract: Any,
    supported_ops: (
        frozenset[str] | set[str] | tuple[str, ...] | list[str] | None
    ) = None,
) -> FacadeDescription:
    """Build a description from live signature + registry + route contract."""
    list_route_methods = _route_list_method_names(attr_name, route_contract)
    applicable_page_twins = {
        twin
        for name in list_route_methods
        if (twin := _page_twin_name(name)) is not None
    }
    # Mixin exposes list_for_context / list_pages_for_context on every runtime
    # facade; only advertise them when the route contract has a matching edge.
    suppressed: set[str] = (
        set()
        if "list_for_context" in list_route_methods
        else {"list_for_context", "list_pages_for_context"}
    )
    ops = set(supported_ops or ())
    listable = (not ops) or ("list" in ops)
    # Advertise only effective public ops: CRUD-ish ∩ supported_ops + discovered
    # routes + facade-specific helpers (search/get_by_name). When supported_ops
    # is omitted (tests), fall back to the historical allow-list.
    crud_allow = {
        "list",
        "list_iter",
        "list_pages",
        "get",
        "create",
        "update",
        "delete",
        "count",
        "list_groups",
    }
    if ops:
        crud_allow = {
            name
            for name in crud_allow
            if name in ops
            or (
                listable and name in {"list_iter", "list_pages", "count", "list_groups"}
            )
        }
    effective_allow = {
        *crud_allow,
        "search_by_name",
        "get_by_name",
        *list_route_methods,
        *applicable_page_twins,
    }
    methods = tuple(
        sorted(
            name
            for name, _obj in inspect.getmembers(
                facade_type, predicate=inspect.isfunction
            )
            if not name.startswith("_")
            and name not in suppressed
            and name in effective_allow
        )
    )
    list_method = getattr(facade_type, "list", None)
    list_params = (
        list_params_from_signature(list_method) if list_method is not None else ()
    )
    identity_kwargs = tuple(sorted(filter_kwarg_map.items()))
    identity_paths = set(filter_kwarg_map.values())
    top_paths = TOP_FILTERABLE_SPEC_PATHS.get(attr_name, ())
    filterable = tuple(sorted(identity_paths | set(top_paths)))
    route_methods: list[str] = list(list_route_methods)
    # Base list_pages is universal; relationship page twins only when the
    # corresponding list_* route exists (avoid advertising ScanResult /
    # Project list_pages_for_context with no edge).
    if "list_pages" in methods:
        route_methods.append("list_pages")
    route_methods.extend(sorted(applicable_page_twins))
    route_selection = _route_selection_pairs(attr_name, route_contract)
    return FacadeDescription(
        attr_name=attr_name,
        resource_name=resource_name,
        methods=methods,
        list_params=list_params,
        identity_kwargs=identity_kwargs,
        filterable_fields=filterable,
        route_methods=tuple(sorted(set(route_methods))),
        route_selection=route_selection,
        scope=scope,
        namespace_scoped=scope is None,
    )


def describe_resource(attr_name: str) -> FacadeDescription:
    r"""Describe a registry resource facade without constructing ``Client``.

    Offline / no-network / no-auth. Raises ``ValueError`` for unknown
    ``attr_name`` (PascalCase registry key, e.g. ``"Finding"``).
    """
    from ..generated.route_contract import ROUTE_CONTRACT
    from ..registry import RESOURCE_REGISTRY
    from .runtime import ResourceRuntimeFacade
    from .specialized import FACADE_CLASS_BY_ATTR

    entry = next(
        (e for e in RESOURCE_REGISTRY if e.attr_name == attr_name),
        None,
    )
    if entry is None:
        raise ValueError(f"Unknown resource attr_name: {attr_name!r}")
    facade_type = FACADE_CLASS_BY_ATTR.get(attr_name, ResourceRuntimeFacade)
    scope = getattr(entry, "scope", None)
    return build_facade_description(
        attr_name=entry.attr_name,
        resource_name=entry.resource_name,
        facade_type=facade_type,
        filter_kwarg_map=dict(entry.filter_kwarg_map),
        scope=scope,
        route_contract=ROUTE_CONTRACT,
        supported_ops=getattr(entry, "supported_ops", None),
    )


__all__ = [
    "FILTER_ENUM_SNIPPETS_RELPATH",
    "TOP_FILTERABLE_SPEC_PATHS",
    "FacadeDescription",
    "ParamInfo",
    "build_facade_description",
    "describe_resource",
    "list_params_from_signature",
]
