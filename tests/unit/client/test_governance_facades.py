"""Unit tests for Agent Governance / Package Firewall / gap facades."""

from __future__ import annotations

from unittest.mock import Mock

from tests.conftest import TEST_NAMESPACE_DEFAULT


def test_client_exposes_governance_and_gap_facades(
    client_with_mock_transport,
) -> None:
    client = client_with_mock_transport
    for attr in (
        "AgentHookEvent",
        "AgentHookPolicyDefinition",
        "AgentHookSettings",
        "PackageFirewallPolicy",
        "SecretRule",
        "EndorIgnoreEntry",
        "ProvisioningResult",
        "ArtifactSignature",
        "AISastCustomerContext",
    ):
        assert hasattr(client, attr)
        assert getattr(client, attr) is not None


def test_agent_hook_event_list_uses_tenant_namespace(
    client_with_mock_transport,
) -> None:
    client = client_with_mock_transport
    client.AgentHookEvent._ops.list = Mock(return_value=[])
    client.AgentHookEvent.list(max_pages=1)
    args, _ = client.AgentHookEvent._ops.list.call_args
    assert args[0] == TEST_NAMESPACE_DEFAULT


def test_package_firewall_policy_list_uses_tenant_namespace(
    client_with_mock_transport,
) -> None:
    client = client_with_mock_transport
    client.PackageFirewallPolicy._ops.list = Mock(return_value=[])
    client.PackageFirewallPolicy.list(max_pages=1)
    args, _ = client.PackageFirewallPolicy._ops.list.call_args
    assert args[0] == TEST_NAMESPACE_DEFAULT
