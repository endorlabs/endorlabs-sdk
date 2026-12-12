"""ProvisioningResult — provisioning outcomes including nested sandbox_config."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.provisioning_result_service import V1ProvisioningResult

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class ProvisioningResult(
    V1ProvisioningResult, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for ProvisioningResult.

    Sandbox governance fields live under ``spec.sandbox_config`` when present.
    """

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("ProvisioningResult")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("ProvisioningResult")


class CreateProvisioningResultPayload(BaseModel):
    """Create payload for ProvisioningResult."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)


def build_create_payload(**kwargs: Any) -> CreateProvisioningResultPayload:
    """Build create payload for ProvisioningResult."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateProvisioningResultPayload, kwargs, attr_name="ProvisioningResult"
    )
