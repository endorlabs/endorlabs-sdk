"""AgentHookSettings — Agent Governance settings for a namespace."""

from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel, Field

from endorlabs.generated.models.agent_hook_settings_service import V1AgentHookSettings

from .consumer.mixin import ConsumerResourceMixin
from .consumer.registry_fields import immutable_fields_for, mutable_fields_for
from .consumer.wire_compat import ConsumerResourceWireMixin


class AgentHookSettings(
    V1AgentHookSettings, ConsumerResourceWireMixin, ConsumerResourceMixin
):
    """Consumer facade model for AgentHookSettings.

    Platform create/update/delete are allowed at the **tenant root** namespace
    only (child-namespace writes return HTTP 400). List/get may still be used
    from a child client depending on propagate / inventory.
    """

    _MUTABLE_FIELDS: ClassVar[list[str]] = mutable_fields_for("AgentHookSettings")
    _IMMUTABLE_FIELDS: ClassVar[list[str]] = immutable_fields_for("AgentHookSettings")


class CreateAgentHookSettingsPayload(BaseModel):
    """Create payload for AgentHookSettings."""

    meta: dict[str, Any] | BaseModel = Field(...)
    spec: dict[str, Any] | BaseModel = Field(...)


def build_create_payload(**kwargs: Any) -> CreateAgentHookSettingsPayload:
    """Build create payload for AgentHookSettings."""
    from ..utils.create_payload import pass_through_create_payload

    return pass_through_create_payload(
        CreateAgentHookSettingsPayload, kwargs, attr_name="AgentHookSettings"
    )
