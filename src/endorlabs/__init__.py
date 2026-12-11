"""Endor Labs SDK.

A Python SDK for the Endor Labs platform.

For agents: ``endorlabs.init()`` materializes skills under
``.endorlabs/_cache/sdk/``; read ``INDEX.md`` via ``discover().index`` first.

Quick start::

    import endorlabs
    from endorlabs import F

    print(endorlabs.discover())  # wheel paths for agents; read bootstrap_paths first

    with endorlabs.Client(tenant="tenant.namespace") as client:
        print(client.whoami())
        projects = client.Project.list(traverse=True, max_pages=1)
        for finding in client.Finding.list_by_project(projects[0]):
            _ = finding.uuid

Filters use string field paths: ``F("spec.level") == "FINDING_LEVEL_CRITICAL"``.
``list_by_project`` / ``list_for_context`` expect resource objects from
``.get()`` or ``.list()`` — not UUID strings. They return ``list[T]`` like
``.list()``. Stitch accessors (``to_dependency_metadata``, …) return
``RouteResult`` — use ``.value`` / ``.first()`` / ``.exactly_one()``
(``.single`` is deprecated) and inspect ``.edge_used`` / ``.warnings``.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from .api_client import APIClient
from .client_surface import Client
from .context.paths import DEFAULT_CONTEXT_DIR
from .core.client_identity import ClientIdentity
from .core.credentials import (
    ApiKeyCredentials,
    BearerCredentials,
)
from .core.exceptions import (
    AGENT_RULE_EXCEPTION_TYPES,
    AmbiguousError,
    ConflictError,
    DeadlineExceededError,
    EndorAPIError,
    EndorRuleError,
    ListQueryPerformanceError,
    LocalContextError,
    MethodNotSupportedError,
    NamespaceScopingError,
    NetworkError,
    NotFoundError,
    OutputShapeRoutingError,
    PermissionDeniedError,
    PortableExamplesError,
    RateLimitError,
    RequestCancelledError,
    RouteNotApplicableError,
    ServerError,
    UnauthorizedError,
    ValidationError,
    WorkflowCompositionError,
    WorkspaceLayoutError,
    map_status_code_to_exception,
)
from .core.filter import F, FilterExpression
from .core.types import ListParameters
from .core.whoami import WhoamiResult
from .operations.pagination import (
    PageCursor,
    ResourcePage,
)
from .resources import (
    dependency_metadata,
    finding,
    installation,
    linter_result,
    malware,
    metric,
    namespace,
    package_version,
    policy,
    project,
    repository,
    repository_version,
    vulnerability,
)
from .resources.scan_dependency_receipt import (
    ScanDependencyReceipt,
    read_scan_dependency_receipt,
)

if TYPE_CHECKING:
    from .context.models import InitStatus
    from .discovery import SdkDiscovery
    from .facade.description import FacadeDescription

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as pkg_version

try:
    __version__ = pkg_version("endorlabs")
except PackageNotFoundError:  # editable tree without install metadata
    __version__ = "0.0.0.dev0"


def agent_knowledge_dir() -> Path:
    """Return site-packages path to the shipped agent knowledge package."""
    from .agent_knowledge import agent_knowledge_dir as _agent_knowledge_dir

    return _agent_knowledge_dir()


def agent_knowledge_index_path() -> Path:
    """Return path to Tier-0 INDEX.md in the shipped agent knowledge package."""
    from .agent_knowledge import (
        agent_knowledge_index_path as _agent_knowledge_index_path,
    )

    return _agent_knowledge_index_path()


def agent_knowledge_manifest() -> dict[str, Any]:
    """Parse MANIFEST.json from the shipped agent knowledge package."""
    from .agent_knowledge import agent_knowledge_manifest as _agent_knowledge_manifest

    return _agent_knowledge_manifest()


def agent_knowledge_rule_ids() -> list[str]:
    """Return bootstrap rule ids from the shipped agent knowledge manifest."""
    from .agent_knowledge import agent_knowledge_rule_ids as _agent_knowledge_rule_ids

    return _agent_knowledge_rule_ids()


def agent_knowledge_bootstrap_paths() -> list[Path]:
    """Return INDEX.md and bootstrap rule paths for harness injection."""
    from .agent_knowledge import (
        agent_knowledge_bootstrap_paths as _agent_knowledge_bootstrap_paths,
    )

    return _agent_knowledge_bootstrap_paths()


def discover() -> SdkDiscovery:
    """Return wheel-shipped discovery paths (read before ``Client()``)."""
    from .discovery import discover as _discover

    return _discover()


# Re-export for type checkers and ``from endorlabs import SdkDiscovery``.
from .discovery import SdkDiscovery  # noqa: E402
from .facade.description import FacadeDescription, describe_resource  # noqa: E402


def init(
    output_dir: str | Path = DEFAULT_CONTEXT_DIR,
    include_openapi: bool = False,
    include_agent_knowledge: bool = True,
    force: bool = False,
    sync_skills: Literal["none", "agents", "claude", "both", "cursor"] = "none",
    client: APIClient | None = None,
) -> InitStatus:
    """Bootstrap Endor Labs context for agentic workflows.

    By default, ``init()`` materializes agent knowledge under ``sdk/``. Pass explicit
    flags to download platform context or mirror skills.

    Args:
        output_dir: Directory to save context files (default: ``DEFAULT_CONTEXT_DIR``).
        include_openapi: Download OpenAPI spec (default: False).
        include_agent_knowledge: Copy agent knowledge to sdk/ (default: True).
        force: Force re-download even if files exist (default: False).
        sync_skills: Mirror skills into ``.agents/skills/`` and/or ``.claude/skills/``
            (``none``, ``agents``, ``claude``, or ``both``). ``cursor`` is a
            deprecated alias for ``agents``.
        client: Optional APIClient instance for OpenAPI download.

    Returns:
        InitStatus with paths to copied and downloaded files.

    Raises:
        UnauthorizedError: If OpenAPI authentication fails.

    Example::

        >>> import endorlabs
        >>> status = endorlabs.init()
        >>> print(status.agent_knowledge_path)
        .endorlabs/_cache/sdk

    """
    from .context import _sync

    return _sync.init(
        output_dir=output_dir,
        include_openapi=include_openapi,
        include_agent_knowledge=include_agent_knowledge,
        force=force,
        sync_skills=sync_skills,
        client=client,
    )


def sync_agent_skills(
    *,
    repo_root: str | Path = ".",
    target: Literal["none", "agents", "claude", "both", "cursor"] = "none",
    source_dir: str | Path | None = None,
) -> dict[str, Path]:
    """Mirror ``endor-*`` skills into ``.agents/skills/`` and/or ``.claude/skills/``."""
    from .context import _sync

    return _sync.sync_agent_skills(
        repo_root=repo_root,
        target=target,
        source_dir=source_dir,
    )


__all__ = [
    "AGENT_RULE_EXCEPTION_TYPES",
    "APIClient",
    "AmbiguousError",
    "ApiKeyCredentials",
    "BearerCredentials",
    "Client",
    "ClientIdentity",
    "ConflictError",
    "DeadlineExceededError",
    "EndorAPIError",
    "EndorRuleError",
    "F",
    "FacadeDescription",
    "FilterExpression",
    "ListParameters",
    "ListQueryPerformanceError",
    "LocalContextError",
    "MethodNotSupportedError",
    "NamespaceScopingError",
    "NetworkError",
    "NotFoundError",
    "OutputShapeRoutingError",
    "PageCursor",
    "PermissionDeniedError",
    "PortableExamplesError",
    "RateLimitError",
    "RequestCancelledError",
    "ResourcePage",
    "RouteNotApplicableError",
    "ScanDependencyReceipt",
    "SdkDiscovery",
    "ServerError",
    "UnauthorizedError",
    "ValidationError",
    "WhoamiResult",
    "WorkflowCompositionError",
    "WorkspaceLayoutError",
    "agent_knowledge_bootstrap_paths",
    "agent_knowledge_dir",
    "agent_knowledge_index_path",
    "agent_knowledge_manifest",
    "agent_knowledge_rule_ids",
    "dependency_metadata",
    "describe_resource",
    "discover",
    "finding",
    "init",
    "installation",
    "linter_result",
    "malware",
    "map_status_code_to_exception",
    "metric",
    "namespace",
    "package_version",
    "policy",
    "project",
    "read_scan_dependency_receipt",
    "repository",
    "repository_version",
    "sync_agent_skills",
    "vulnerability",
]
