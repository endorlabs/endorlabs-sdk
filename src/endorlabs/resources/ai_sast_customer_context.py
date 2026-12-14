"""AISastCustomerContext — tenant AI-SAST customer context records."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.a_i_sast_customer_context_service import (
    V1AISastCustomerContext,
)

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class AISastCustomerContext(
    V1AISastCustomerContext, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for AISastCustomerContext."""

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("AISastCustomerContext")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for(
        "AISastCustomerContext"
    )


class CreateAISastCustomerContextPayload(BaseModel):
    """Create payload for AISastCustomerContext."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)
    propagate: bool | None = Field(False, description="Propagate to child namespaces")


def build_create_payload(**kwargs: Any) -> CreateAISastCustomerContextPayload:
    """Build create payload for AISastCustomerContext."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateAISastCustomerContextPayload,
        kwargs,
        attr_name="AISastCustomerContext",
    )
