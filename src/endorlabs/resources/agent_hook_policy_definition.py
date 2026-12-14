"""AgentHookPolicyDefinition — Agent Governance policy definitions."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.agent_hook_policy_definition_service import (
    V1AgentHookPolicyDefinition,
)

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class AgentHookPolicyDefinition(
    V1AgentHookPolicyDefinition, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for AgentHookPolicyDefinition."""

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for(
        "AgentHookPolicyDefinition"
    )
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for(
        "AgentHookPolicyDefinition"
    )


class CreateAgentHookPolicyDefinitionPayload(BaseModel):
    """Create payload for AgentHookPolicyDefinition."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)
    propagate: bool | None = Field(False, description="Propagate to child namespaces")


def build_create_payload(**kwargs: Any) -> CreateAgentHookPolicyDefinitionPayload:
    """Build create payload for AgentHookPolicyDefinition."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateAgentHookPolicyDefinitionPayload,
        kwargs,
        attr_name="AgentHookPolicyDefinition",
    )
