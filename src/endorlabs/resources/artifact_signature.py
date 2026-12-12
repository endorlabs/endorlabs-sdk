"""ArtifactSignature — signed artifact attestation records."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.artifact_signature_service import V1ArtifactSignature

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class ArtifactSignature(
    V1ArtifactSignature, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for ArtifactSignature."""

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("ArtifactSignature")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("ArtifactSignature")


class CreateArtifactSignaturePayload(BaseModel):
    """Create payload for ArtifactSignature."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)


def build_create_payload(**kwargs: Any) -> CreateArtifactSignaturePayload:
    """Build create payload for ArtifactSignature."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateArtifactSignaturePayload, kwargs, attr_name="ArtifactSignature"
    )
