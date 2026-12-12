"""Integration tests for Agent Governance and Package Firewall policy facades."""

from __future__ import annotations

import pytest

import endorlabs
from tests.conftest import TEST_MAX_PAGES
from tests.integration.conftest import log_list_kwargs


@pytest.mark.integration
class TestAgentGovernanceFacades:
    """List/get AgentHook* and PackageFirewallPolicy in the integration namespace."""

    @pytest.fixture(autouse=True)
    def setup_fast(self, api_client, namespace) -> None:
        self.client = api_client
        self.namespace = namespace
        self.endor_client = endorlabs.Client(tenant=namespace, api_client=api_client)

    def test_agent_hook_event_list(self) -> None:
        result = self.endor_client.AgentHookEvent.list(**log_list_kwargs())
        assert isinstance(result, list)
        if not result:
            pytest.skip("No AgentHookEvent rows in tenant (empty inventory)")
        assert all(getattr(row, "uuid", None) for row in result)

    def test_agent_hook_event_get(self) -> None:
        items = self.endor_client.AgentHookEvent.list(**log_list_kwargs())
        if not items:
            pytest.skip("No AgentHookEvent rows in tenant (empty inventory)")
        got = self.endor_client.AgentHookEvent.get(items[0])
        assert got is not None
        assert got.uuid == items[0].uuid

    def test_agent_hook_policy_definition_list(self) -> None:
        result = self.endor_client.AgentHookPolicyDefinition.list(
            max_pages=TEST_MAX_PAGES
        )
        assert isinstance(result, list)
        if not result:
            pytest.skip("No AgentHookPolicyDefinition rows in tenant")
        assert all(getattr(row, "uuid", None) for row in result)

    def test_agent_hook_settings_list(self) -> None:
        result = self.endor_client.AgentHookSettings.list(max_pages=TEST_MAX_PAGES)
        assert isinstance(result, list)
        if not result:
            pytest.skip("No AgentHookSettings rows in tenant")
        assert all(getattr(row, "uuid", None) for row in result)

    def test_package_firewall_policy_list(self) -> None:
        result = self.endor_client.PackageFirewallPolicy.list(max_pages=TEST_MAX_PAGES)
        assert isinstance(result, list)
        if not result:
            pytest.skip("No PackageFirewallPolicy rows in tenant")
        assert all(getattr(row, "uuid", None) for row in result)

    @pytest.mark.parametrize(
        "attr_name",
        [
            "SecretRule",
            "EndorIgnoreEntry",
            "ProvisioningResult",
            "ArtifactSignature",
            "AISastCustomerContext",
        ],
    )
    def test_public_tier1_list(self, attr_name: str) -> None:
        facade = getattr(self.endor_client, attr_name)
        result = facade.list(max_pages=TEST_MAX_PAGES)
        assert isinstance(result, list)
        if not result:
            pytest.skip(f"No {attr_name} rows in tenant")
        assert all(getattr(row, "uuid", None) for row in result)
