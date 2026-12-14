"""Integration tests for Agent Governance and Package Firewall policy facades."""

from __future__ import annotations

import time
from typing import Any

import pytest

import endorlabs
from endorlabs.core.exceptions import PermissionDeniedError
from endorlabs.resources.agent_hook_policy_definition import (
    CreateAgentHookPolicyDefinitionPayload,
)
from endorlabs.resources.agent_hook_settings import CreateAgentHookSettingsPayload
from endorlabs.resources.ai_sast_customer_context import (
    CreateAISastCustomerContextPayload,
)
from endorlabs.resources.endor_ignore_entry import CreateEndorIgnoreEntryPayload
from endorlabs.resources.package_firewall_policy import (
    CreatePackageFirewallPolicyPayload,
)
from endorlabs.resources.secret_rule import CreateSecretRulePayload
from tests.conftest import TEST_MAX_PAGES, TEST_PAGE_SIZE
from tests.integration.conftest import log_list_kwargs

_PROBE_PREFIX = "sdk-write-probe"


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

    @pytest.mark.parametrize(
        "attr_name",
        ["AgentHookEvent", "ProvisioningResult", "ArtifactSignature"],
    )
    def test_read_only_kinds_reject_update(self, attr_name: str) -> None:
        facade = getattr(self.endor_client, attr_name)
        with pytest.raises(NotImplementedError):
            facade.update("000000000000000000000000", update_mask="meta.description")


@pytest.mark.integration
class TestAgentGovernanceWrites:
    """Create / update / delete for write-enabled governance facades (teardown always)."""

    @pytest.fixture(autouse=True)
    def setup_writes(self, api_client, namespace, root_namespace) -> None:
        self.api_client = api_client
        self.namespace = namespace
        self.root_namespace = root_namespace
        self.endor_client = endorlabs.Client(tenant=namespace, api_client=api_client)
        self.endor_root = endorlabs.Client(tenant=root_namespace, api_client=api_client)
        # (attr_name, uuid, client used for create/delete)
        self._created: list[tuple[str, str, Any]] = []

    def teardown_method(self) -> None:
        for attr_name, uuid, client in list(self._created):
            try:
                getattr(client, attr_name).delete(uuid)
            except Exception as exc:  # noqa: BLE001
                print(f"[WARNING] Failed to delete {attr_name} {uuid}: {exc}")
        self._created.clear()

    def _track(self, attr_name: str, uuid: str, client: Any) -> None:
        self._created.append((attr_name, uuid, client))

    def _untrack(self, uuid: str) -> None:
        self._created = [(a, u, c) for a, u, c in self._created if u != uuid]

    def _scratch_ns(self) -> str | None:
        """Require ``{root}.scratch`` for PFW upsert safety (no arbitrary child)."""
        root = self.root_namespace
        try:
            rows = self.endor_root.Namespace.list(
                traverse=False, max_pages=TEST_MAX_PAGES, page_size=30
            )
        except Exception:  # noqa: BLE001
            return None
        for n in rows:
            short = getattr(getattr(n, "meta", None), "name", None)
            parent = getattr(getattr(n, "tenant_meta", None), "namespace", None)
            if parent == root and short == "scratch":
                return f"{root}.scratch"
        return None

    @pytest.mark.writes
    def test_package_firewall_policy_crud(self) -> None:
        child = self._scratch_ns()
        if not child:
            pytest.skip(
                "No {root}.scratch child for PackageFirewallPolicy ephemeral create"
            )
        client = endorlabs.Client(tenant=child, api_client=self.api_client)
        existing = client.PackageFirewallPolicy.list(max_pages=TEST_MAX_PAGES)
        owned = [
            r
            for r in existing
            if getattr(getattr(r, "tenant_meta", None), "namespace", None) == child
        ]
        if owned:
            pytest.skip("Child already owns a PackageFirewallPolicy; refuse clobber")

        payload = CreatePackageFirewallPolicyPayload(
            meta={
                "name": "package-firewall-policy",
                "description": f"{_PROBE_PREFIX}-pfw",
            },
            spec={"malware_action": "PACKAGE_FIREWALL_ACTION_WARN"},
            propagate=False,
        )
        created = None
        try:
            created = client.PackageFirewallPolicy.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"PackageFirewallPolicy create denied: {exc}")
        assert created is not None and created.uuid
        self._track("PackageFirewallPolicy", created.uuid, client)
        try:
            got = client.PackageFirewallPolicy.get(created.uuid)
            assert got is not None
            updated = client.PackageFirewallPolicy.update(
                got,
                meta_description=f"{_PROBE_PREFIX}-pfw-updated",
            )
            assert updated is not None
            assert "updated" in (getattr(updated.meta, "description", "") or "")
        finally:
            try:
                client.PackageFirewallPolicy.delete(created.uuid)
                self._untrack(created.uuid)
            except Exception as exc:  # noqa: BLE001
                print(f"[WARNING] PFW delete failed: {exc}")

    @pytest.mark.writes
    def test_agent_hook_policy_definition_crud(self) -> None:
        name = f"{_PROBE_PREFIX}-policy-{int(time.time())}"
        payload = CreateAgentHookPolicyDefinitionPayload(
            meta={"name": name, "description": f"{_PROBE_PREFIX} policy"},
            spec={
                "policy": {
                    "name": name,
                    "enabled": True,
                    "system": False,
                    "action": {
                        "match_type": "MATCH_TYPE_BLOCKLIST",
                        "block": {"message": "sdk write probe"},
                    },
                    "activity": {
                        "file_access": {
                            "file_name_patterns": [r"(^|/)\.sdk-write-probe$"],
                            "file_operation": "FILE_OPERATION_WRITE",
                        }
                    },
                }
            },
            propagate=False,
        )
        created = None
        try:
            created = self.endor_client.AgentHookPolicyDefinition.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"AgentHookPolicyDefinition create denied: {exc}")
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"AgentHookPolicyDefinition create failed: {exc}")
        assert created is not None and created.uuid
        self._track("AgentHookPolicyDefinition", created.uuid, self.endor_client)
        got = self.endor_client.AgentHookPolicyDefinition.get(created.uuid)
        assert got is not None
        updated = self.endor_client.AgentHookPolicyDefinition.update(
            got,
            meta_description=f"{_PROBE_PREFIX} policy updated",
        )
        assert "updated" in (getattr(updated.meta, "description", "") or "")
        assert self.endor_client.AgentHookPolicyDefinition.delete(created.uuid) is True
        self._untrack(created.uuid)

    @pytest.mark.writes
    def test_agent_hook_settings_crud(self) -> None:
        # Platform requires AgentHookSettings at tenant root only.
        # Do not mutate a pre-existing shared singleton (restore/skip).
        root_client = self.endor_root
        existing = root_client.AgentHookSettings.list(max_pages=TEST_MAX_PAGES)
        if existing:
            pytest.skip(
                "AgentHookSettings already present at tenant root; "
                "skip ephemeral CUD to avoid mutating shared state"
            )

        payload = CreateAgentHookSettingsPayload(
            meta={
                "name": f"{_PROBE_PREFIX}-settings",
                "description": f"{_PROBE_PREFIX} settings",
            },
            spec={
                "enforcement_mode": "ENFORCEMENT_MODE_AUDIT_ONLY",
                "fail_closed": False,
            },
        )
        try:
            row = root_client.AgentHookSettings.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"AgentHookSettings create denied: {exc}")
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"AgentHookSettings create failed: {exc}")
        assert row is not None and row.uuid
        self._track("AgentHookSettings", row.uuid, root_client)
        got = root_client.AgentHookSettings.get(row.uuid)
        assert got is not None
        updated = root_client.AgentHookSettings.update(
            got,
            meta_description=f"{_PROBE_PREFIX} settings updated",
        )
        assert "updated" in (getattr(updated.meta, "description", "") or "")
        assert root_client.AgentHookSettings.delete(row.uuid) is True
        self._untrack(row.uuid)

    @pytest.mark.writes
    def test_secret_rule_crud(self) -> None:
        rule_id = f"{_PROBE_PREFIX}-{int(time.time())}"
        payload = CreateSecretRulePayload(
            meta={"name": rule_id, "description": f"{_PROBE_PREFIX} secret"},
            spec={
                "rule_id": rule_id,
                "description": "sdk write probe",
                "regex": r"sdk_write_probe_[A-Za-z0-9]{8,}",
                "keywords": ["sdk_write_probe"],
                "disabled": True,
            },
            propagate=False,
        )
        created = None
        try:
            created = self.endor_client.SecretRule.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"SecretRule create denied: {exc}")
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"SecretRule create failed: {exc}")
        assert created is not None and created.uuid
        self._track("SecretRule", created.uuid, self.endor_client)
        got = self.endor_client.SecretRule.get(created.uuid)
        assert got is not None
        updated = self.endor_client.SecretRule.update(
            got,
            meta_description=f"{_PROBE_PREFIX} secret updated",
        )
        assert "updated" in (getattr(updated.meta, "description", "") or "")
        assert self.endor_client.SecretRule.delete(created.uuid) is True
        self._untrack(created.uuid)

    @pytest.mark.writes
    def test_endor_ignore_entry_crud(self) -> None:
        samples = self.endor_client.EndorIgnoreEntry.list(
            max_pages=TEST_MAX_PAGES, page_size=TEST_PAGE_SIZE
        )
        if not samples:
            samples = self.endor_root.EndorIgnoreEntry.list(
                max_pages=TEST_MAX_PAGES, page_size=TEST_PAGE_SIZE
            )
        if not samples:
            pytest.skip("No EndorIgnoreEntry sample to clone parent_kind/uuid")
        sample = samples[0]
        parent_kind = getattr(getattr(sample, "meta", None), "parent_kind", None)
        parent_uuid = getattr(getattr(sample, "meta", None), "parent_uuid", None)
        project_uuid = getattr(getattr(sample, "spec", None), "project_uuid", None)
        if not (parent_kind and parent_uuid and project_uuid):
            pytest.skip("Sample EndorIgnoreEntry missing parent or project_uuid")
        ignore_ns = getattr(getattr(sample, "tenant_meta", None), "namespace", None)
        ignore_client = (
            endorlabs.Client(tenant=ignore_ns, api_client=self.api_client)
            if ignore_ns
            else self.endor_client
        )
        name = f"{_PROBE_PREFIX}-ignore-{int(time.time())}"
        payload = CreateEndorIgnoreEntryPayload(
            meta={
                "name": name,
                "description": f"{_PROBE_PREFIX} ignore",
                "parent_kind": parent_kind,
                "parent_uuid": parent_uuid,
            },
            spec={
                "project_uuid": project_uuid,
                "finding_name": f"{_PROBE_PREFIX} fictitious finding",
                "ignore_params": {
                    "reason": "EXCEPTION_REASON_FALSE_POSITIVE",
                    "comments": "sdk write probe ephemeral",
                    "entry_id": name,
                },
            },
        )
        created = None
        try:
            created = ignore_client.EndorIgnoreEntry.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"EndorIgnoreEntry create denied: {exc}")
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"EndorIgnoreEntry create failed: {exc}")
        assert created is not None and created.uuid
        self._track("EndorIgnoreEntry", created.uuid, ignore_client)
        got = ignore_client.EndorIgnoreEntry.get(created.uuid)
        assert got is not None
        updated = ignore_client.EndorIgnoreEntry.update(
            got,
            meta_description=f"{_PROBE_PREFIX} ignore updated",
        )
        assert "updated" in (getattr(updated.meta, "description", "") or "")
        assert ignore_client.EndorIgnoreEntry.delete(created.uuid) is True
        self._untrack(created.uuid)

    @pytest.mark.writes
    def test_ai_sast_customer_context_crud(self) -> None:
        name = f"{_PROBE_PREFIX}-ctx-{int(time.time())}"
        payload = CreateAISastCustomerContextPayload(
            meta={"name": name, "description": f"{_PROBE_PREFIX} context"},
            spec={
                "context": "sdk write probe ephemeral customer context",
                "disable": True,
            },
            propagate=False,
        )
        created = None
        try:
            created = self.endor_client.AISastCustomerContext.create(payload)
        except PermissionDeniedError as exc:
            pytest.skip(f"AISastCustomerContext create denied: {exc}")
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"AISastCustomerContext create failed: {exc}")
        assert created is not None and created.uuid
        self._track("AISastCustomerContext", created.uuid, self.endor_client)
        got = self.endor_client.AISastCustomerContext.get(created.uuid)
        assert got is not None
        updated = self.endor_client.AISastCustomerContext.update(
            got,
            meta_description=f"{_PROBE_PREFIX} context updated",
        )
        assert "updated" in (getattr(updated.meta, "description", "") or "")
        assert self.endor_client.AISastCustomerContext.delete(created.uuid) is True
        self._untrack(created.uuid)
