"""SecretRule — tenant secret-detection rule definitions."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.secret_rule_service import V1SecretRule

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class SecretRule(V1SecretRule, ConsumerResourceWireMixin, ConsumerResourceMixin):
    """Consumer facade model for SecretRule."""

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("SecretRule")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("SecretRule")


class CreateSecretRulePayload(BaseModel):
    """Create payload for SecretRule."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)
    propagate: bool | None = Field(False, description="Propagate to child namespaces")


def build_create_payload(**kwargs: Any) -> CreateSecretRulePayload:
    """Build create payload for SecretRule."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateSecretRulePayload, kwargs, attr_name="SecretRule"
    )
