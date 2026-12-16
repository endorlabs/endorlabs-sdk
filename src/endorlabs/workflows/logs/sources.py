"""Shared PackageFirewallLog / AgentHookEvent list and count adapters."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, cast

if TYPE_CHECKING:
    from endorlabs.client_surface import Client

# CLI / workflow tokens (product ontology). Wire paths stay kebab-case.
LogSource = Literal["package-firewall-logs", "policy-violations"]

SOURCE_RESOURCE: dict[LogSource, str] = {
    "package-firewall-logs": "package-firewall-logs",
    "policy-violations": "agent-hook-events",
}

# Product token ``policy-violations`` means the filtered true subset, not the
# full AgentHookEvent stream (events without a violation judgment exist).
POLICY_VIOLATION_FILTER = "spec.has_policy_violation==true"


def row_to_dict(row: Any) -> dict[str, Any]:
    """Serialize a facade model or dict row to a plain JSON-compatible dict."""
    if isinstance(row, dict):
        return cast("dict[str, Any]", row)
    dump = getattr(row, "model_dump", None)
    if callable(dump):
        data = dump(mode="json", exclude_none=False)
        if isinstance(data, dict):
            return cast("dict[str, Any]", data)
    raise TypeError(f"Unsupported log row type: {type(row)!r}")


def _combine_filters(*parts: str | None) -> str | None:
    cleaned = [p.strip() for p in parts if p and p.strip()]
    if not cleaned:
        return None
    if len(cleaned) == 1:
        return cleaned[0]
    return " and ".join(f"({p})" for p in cleaned)


def _list_wire_dicts(
    facade: Any,
    *,
    namespace: str,
    filter_expr: str | None,
    traverse: bool = False,
) -> list[dict[str, Any]]:
    """List returning shallow copies of wire JSON (preserves unknown keys)."""
    kwargs: dict[str, Any] = {
        "namespace": namespace,
        "traverse": traverse,
        "return_raw_dicts": True,
    }
    if filter_expr:
        kwargs["filter"] = filter_expr
    rows = facade.list(**kwargs)
    return [cast("dict[str, Any]", row) for row in rows]


def count_package_firewall(
    client: Client,
    *,
    namespace: str,
    filter_expr: str | None,
) -> int:
    """Count PackageFirewallLog rows in one namespace (no traverse)."""
    kwargs: dict[str, Any] = {"namespace": namespace, "traverse": False}
    if filter_expr:
        kwargs["filter"] = filter_expr
    return int(client.PackageFirewallLog.count(**kwargs))


def count_agent_hook_events(
    client: Client,
    *,
    namespace: str,
    filter_expr: str | None,
) -> int:
    """Count AgentHookEvent policy-violation rows in one namespace."""
    kwargs: dict[str, Any] = {
        "namespace": namespace,
        "traverse": False,
        "filter": _combine_filters(POLICY_VIOLATION_FILTER, filter_expr),
    }
    return int(client.AgentHookEvent.count(**kwargs))


def count_log_events(
    client: Client,
    source: LogSource,
    *,
    namespace: str,
    filter_expr: str | None = None,
) -> int:
    """Count log events for ``source`` in one namespace (no traverse)."""
    if source == "package-firewall-logs":
        return count_package_firewall(
            client, namespace=namespace, filter_expr=filter_expr
        )
    if source == "policy-violations":
        return count_agent_hook_events(
            client, namespace=namespace, filter_expr=filter_expr
        )
    raise ValueError(f"Unknown source: {source!r}")


def list_package_firewall(
    client: Client,
    *,
    namespace: str,
    filter_expr: str | None,
    traverse: bool = False,
) -> list[dict[str, Any]]:
    """List PackageFirewallLog rows as wire dicts (unknown keys preserved)."""
    return _list_wire_dicts(
        client.PackageFirewallLog,
        namespace=namespace,
        filter_expr=filter_expr,
        traverse=traverse,
    )


def list_agent_hook_events(
    client: Client,
    *,
    namespace: str,
    filter_expr: str | None,
    traverse: bool = False,
) -> list[dict[str, Any]]:
    """List AgentHookEvent policy-violation rows as wire dicts."""
    return _list_wire_dicts(
        client.AgentHookEvent,
        namespace=namespace,
        filter_expr=_combine_filters(POLICY_VIOLATION_FILTER, filter_expr),
        traverse=traverse,
    )


def list_log_events(
    client: Client,
    source: LogSource,
    *,
    namespace: str,
    filter_expr: str | None = None,
    traverse: bool = False,
) -> list[dict[str, Any]]:
    """List full log rows for ``source``."""
    if source == "package-firewall-logs":
        return list_package_firewall(
            client,
            namespace=namespace,
            filter_expr=filter_expr,
            traverse=traverse,
        )
    if source == "policy-violations":
        return list_agent_hook_events(
            client,
            namespace=namespace,
            filter_expr=filter_expr,
            traverse=traverse,
        )
    raise ValueError(f"Unknown source: {source!r}")


__all__ = [
    "SOURCE_RESOURCE",
    "LogSource",
    "count_agent_hook_events",
    "count_log_events",
    "count_package_firewall",
    "list_agent_hook_events",
    "list_log_events",
    "list_package_firewall",
    "row_to_dict",
]
