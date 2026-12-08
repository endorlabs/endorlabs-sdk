"""Tests for Client.whoami() method.

Verifies identity resolution via AuthorizationPolicy filtering
by spec.clause containing the API key.
"""

from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest

import endorlabs
from endorlabs.api_client import APIClient
from endorlabs.client_surface import Client
from endorlabs.core.exceptions import ValidationError
from endorlabs.core.whoami import WhoamiResult, identity_from_auth_payload
from tests.conftest import TEST_NAMESPACE_DEFAULT


def test_identity_from_auth_payload_prefers_email() -> None:
    assert (
        identity_from_auth_payload(
            {
                "user": {
                    "meta": {"name": "fallback@endor"},
                    "spec": {"email": "user@example.com", "user_name": "u"},
                }
            }
        )
        == "user@example.com"
    )


def test_identity_from_auth_payload_meta_name() -> None:
    assert (
        identity_from_auth_payload({"user": {"meta": {"name": "user@endor.ai@endor"}}})
        == "user@endor.ai@endor"
    )


def test_whoami_result_second_positional_is_authentication_source() -> None:
    """Positional arg 2 remains authentication_source (tenant is keyword-only-ish)."""
    result = WhoamiResult("alice", "github")
    assert result.identity == "alice"
    assert result.authentication_source == "github"
    assert result.tenant is None


@pytest.fixture
def mock_api_client() -> Mock:
    """Create a mock APIClient with api-key auth attributes."""
    mock = Mock(spec=APIClient)
    mock.auth_type = "api-key"
    mock.is_api_key_auth = True
    mock.key = "endr+" + "TestKey123"
    mock.get_user_info.return_value = None
    return mock


@pytest.fixture
def client_with_api_key(mock_api_client: Mock) -> Client:
    """Client with mock api-key transport."""
    return endorlabs.Client(
        api_client=mock_api_client,
        tenant=TEST_NAMESPACE_DEFAULT,
    )


class TestWhoAmI:
    """Tests for Client.whoami()."""

    def test_whoami_returns_meta_name_on_match(
        self,
        client_with_api_key: Client,
    ) -> None:
        """whoami returns meta.name from matching AuthorizationPolicy."""
        mock_policy = Mock()
        mock_policy.meta.name = "user@example.com"

        client_with_api_key.AuthorizationPolicy._ops.list = Mock(
            return_value=[mock_policy],
        )

        result = client_with_api_key.whoami()
        assert result == "user@example.com"
        assert result.identity == "user@example.com"
        assert result.tenant == TEST_NAMESPACE_DEFAULT

    def test_whoami_returns_none_when_no_match(
        self,
        client_with_api_key: Client,
    ) -> None:
        """whoami returns None when no AuthorizationPolicy matches."""
        client_with_api_key.AuthorizationPolicy._ops.list = Mock(
            return_value=[],
        )

        result = client_with_api_key.whoami()
        assert not result
        assert result.identity is None

    def test_whoami_returns_none_for_browser_auth(self) -> None:
        """whoami returns empty result when browser auth has no token metadata."""
        mock = Mock(spec=APIClient)
        mock.auth_type = "browser"
        mock.is_api_key_auth = False
        mock.key = None
        mock.bearer_token_for_metadata.return_value = None
        mock.get_user_info.return_value = None
        client = endorlabs.Client(
            api_client=mock,
            tenant=TEST_NAMESPACE_DEFAULT,
        )
        result = client.whoami()
        assert not result
        assert result.identity is None

    def test_whoami_browser_jwt_expiration_fallback(self) -> None:
        """whoami decodes JWT exp when /v1/auth is unavailable."""
        import base64
        import json

        expired_at = datetime.now(UTC) - timedelta(hours=1)
        exp_unix = int(expired_at.timestamp())
        payload = (
            base64.urlsafe_b64encode(json.dumps({"exp": exp_unix}).encode())
            .decode()
            .rstrip("=")
        )
        token = f"aaa.{payload}.bbb"
        mock = Mock(spec=APIClient)
        mock.auth_type = "browser"
        mock.is_api_key_auth = False
        mock.key = None
        mock.bearer_token_for_metadata.return_value = token
        mock.get_user_info.return_value = None
        client = endorlabs.Client(
            api_client=mock,
            tenant=TEST_NAMESPACE_DEFAULT,
        )
        result = client.whoami()
        assert result.identity is None
        assert result.expiration_source == "jwt"
        assert result.expiration_time == datetime.fromtimestamp(exp_unix, tz=UTC)
        assert result.is_expired is True

    def test_whoami_includes_v1_auth_expiration(
        self, client_with_api_key: Client
    ) -> None:
        """whoami surfaces expiration_time from /v1/auth."""
        future = datetime.now(UTC).replace(microsecond=0) + timedelta(days=30)
        client_with_api_key._client.get_user_info.return_value = {
            "authentication_source": "api-key",
            "expiration_time": future.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "user": {"spec": {"email": "sdk-user@endor.ai"}},
        }
        result = client_with_api_key.whoami()
        assert result.identity == "sdk-user@endor.ai"
        assert result.expiration_source == "v1_auth"
        assert result.expiration_time == future
        assert result.is_expired is False

    def test_whoami_returns_none_when_meta_is_none(
        self,
        client_with_api_key: Client,
    ) -> None:
        """whoami returns None when matching policy has no meta."""
        mock_policy = Mock()
        mock_policy.meta = None

        client_with_api_key.AuthorizationPolicy._ops.list = Mock(
            return_value=[mock_policy],
        )

        result = client_with_api_key.whoami()
        assert not result
        assert result.identity is None

    def test_whoami_raises_on_closed_client(self) -> None:
        """whoami raises ValidationError on a closed client."""
        mock = Mock(spec=APIClient)
        mock.auth_type = "api-key"
        mock.is_api_key_auth = True
        mock.key = "endr+" + "TestKey"
        mock.get_user_info.return_value = None
        client = endorlabs.Client(
            api_client=mock,
            tenant=TEST_NAMESPACE_DEFAULT,
        )
        # Simulate closed client
        client._client = None

        with pytest.raises(ValidationError, match="closed"):
            client.whoami()

    def test_whoami_filter_contains_key(
        self,
        client_with_api_key: Client,
        mock_api_client: Mock,
    ) -> None:
        """whoami passes filter with spec.clause contains the API key."""
        mock_list = Mock(return_value=[])
        client_with_api_key.AuthorizationPolicy._ops.list = mock_list

        client_with_api_key.whoami()

        mock_list.assert_called_once()
        args, _kwargs = mock_list.call_args
        # _ops.list is called with (namespace, list_params, max_pages)
        # Check that list_params.filter contains the key
        list_params = args[1]
        assert list_params is not None
        assert "endr+" + "TestKey123" in (list_params.filter or "")
        assert list_params.page_size == 1
        assert args[2] == 1

    def test_whoami_returns_none_when_api_key_missing(
        self,
        mock_api_client: Mock,
    ) -> None:
        """whoami returns None when auth is api-key but key is missing."""
        mock_api_client.key = None
        client = endorlabs.Client(
            api_client=mock_api_client,
            tenant=TEST_NAMESPACE_DEFAULT,
        )
        assert not client.whoami()

    def test_whoami_prefers_v1_auth_email(self, client_with_api_key: Client) -> None:
        """whoami returns canonical email from /v1/auth when available."""
        client_with_api_key._client.get_user_info.return_value = {
            "user": {"spec": {"email": "sdk-user@endor.ai"}}
        }
        result = client_with_api_key.whoami()
        assert result == "sdk-user@endor.ai"

    def test_whoami_falls_back_to_policy_lookup(
        self,
        client_with_api_key: Client,
    ) -> None:
        """whoami falls back to AuthorizationPolicy lookup when v1/auth is empty."""
        client_with_api_key._client.get_user_info.return_value = {}
        mock_policy = Mock()
        mock_policy.meta.name = "fallback@endor.ai"
        client_with_api_key.AuthorizationPolicy._ops.list = Mock(
            return_value=[mock_policy]
        )

        assert client_with_api_key.whoami() == "fallback@endor.ai"

    def test_whoami_returns_none_when_policy_lookup_fails(
        self,
        client_with_api_key: Client,
    ) -> None:
        """whoami does not raise when fallback AuthorizationPolicy lookup fails."""
        client_with_api_key._client.get_user_info.return_value = {}
        client_with_api_key.AuthorizationPolicy._ops.list = Mock(
            side_effect=RuntimeError("401 Unauthorized")
        )
        assert not client_with_api_key.whoami()
