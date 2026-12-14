"""EndorIgnoreEntry — tenant `.endorignore` / ignore-rule entries."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.endor_ignore_entry_service import V1EndorIgnoreEntry

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class EndorIgnoreEntry(
    V1EndorIgnoreEntry, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for EndorIgnoreEntry."""

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("EndorIgnoreEntry")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("EndorIgnoreEntry")


class CreateEndorIgnoreEntryPayload(BaseModel):
    """Create payload for EndorIgnoreEntry."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)
    context: dict[str, Any] | BaseModel | None = Field(
        None, description="Optional scan context for the ignore entry"
    )


def build_create_payload(**kwargs: Any) -> CreateEndorIgnoreEntryPayload:
    """Build create payload for EndorIgnoreEntry."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateEndorIgnoreEntryPayload, kwargs, attr_name="EndorIgnoreEntry"
    )
