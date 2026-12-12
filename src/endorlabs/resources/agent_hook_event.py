"""AgentHookEvent — Policy Violations (Agent Governance) log rows."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.agent_hook_event_service import V1AgentHookEvent

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class AgentHookEvent(
    V1AgentHookEvent, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for AgentHookEvent (generated wire shape).

    Product ontology: Policy Violations. Wire path remains ``agent-hook-events``.
    Distinct from ``AgentTelemetry`` (Agents Hub / Agent Kit API call metering).
    """

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("AgentHookEvent")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("AgentHookEvent")


class CreateAgentHookEventPayload(BaseModel):
    """Create payload for AgentHookEvent (rarely used by consumers)."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)


def build_create_payload(**kwargs: Any) -> CreateAgentHookEventPayload:
    """Build create payload for AgentHookEvent."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateAgentHookEventPayload, kwargs, attr_name="AgentHookEvent"
    )
