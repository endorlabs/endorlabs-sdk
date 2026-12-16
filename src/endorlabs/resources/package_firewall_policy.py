"""PackageFirewallPolicy — Package Firewall policy for a namespace."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.package_firewall_policy_service import (
    V1PackageFirewallPolicy,
)

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class PackageFirewallPolicy(
    V1PackageFirewallPolicy, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for PackageFirewallPolicy.

    Distinct from ``PackageFirewallLog`` (audit events) and from nested
    ``SystemConfig`` package-firewall configuration.
    """

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("PackageFirewallPolicy")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for(
        "PackageFirewallPolicy"
    )


class CreatePackageFirewallPolicyPayload(BaseModel):
    """Create payload for PackageFirewallPolicy."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)
    propagate: bool | None = Field(False, description="Propagate to child namespaces")


def build_create_payload(**kwargs: Any) -> CreatePackageFirewallPolicyPayload:
    """Build create payload for PackageFirewallPolicy."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreatePackageFirewallPolicyPayload,
        kwargs,
        attr_name="PackageFirewallPolicy",
    )
