"""Tests for browser OAuth authentication server.

get_token() rejects CI environments before mocks apply (see
test_get_token_prevents_ci_usage). Other get_token() tests use
@pytest.mark.interactive and are excluded in CI (-m "not interactive").
Run locally: pytest tests/unit/platform/transport/test_auth_server.py -m interactive.
For a real browser token, use `uv run endor-auth refresh` — not pytest.
"""

import contextlib
import os
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC
from http.server import HTTPServer
from io import BytesIO
from unittest.mock import Mock, patch

import pytest

import endorlabs.auth_server as auth_server_mod
from endorlabs.auth_server import (
    AUTH_METHODS,
    _append_query_params,
    _bind_callback_server,
    _make_token_handler,
    get_token,
)
from endorlabs.core.exceptions import ValidationError

_TEST_STATE = "expected-oauth-state"


class _FakeRequestSocket:
    """Minimal socket stand-in for BaseHTTPRequestHandler without a live server."""

    def __init__(self, request_bytes: bytes) -> None:
        super().__init__()
        self._rfile = BytesIO(request_bytes)
        self._wfile = BytesIO()

    def makefile(self, mode: str, _bufsize: int | None = None) -> BytesIO:
        if "r" in mode:
            return self._rfile
        return self._wfile

    def sendall(self, data: bytes) -> None:
        self._wfile.write(data)

    def close(self) -> None:
        return None


def _invoke_handler(
    handler_cls: type,
    query: str,
) -> tuple[int | None, str | None, bytes]:
    """Drive TokenHandler.do_GET via a fake socket (no bind / thread / wait)."""
    auth_server_mod._captured_token = None
    request = (
        f"GET /?{query} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n"
    ).encode()
    sock = _FakeRequestSocket(request)
    # BaseHTTPRequestHandler.__init__ reads the request and calls handle().
    _ = handler_cls(sock, ("127.0.0.1", 0), Mock())
    raw = sock._wfile.getvalue()
    status: int | None = None
    body = b""
    if raw.startswith(b"HTTP/"):
        header, _, body = raw.partition(b"\r\n\r\n")
        status_line = header.split(b"\r\n", 1)[0]
        parts = status_line.split(b" ", 2)
        if len(parts) >= 2:
            with contextlib.suppress(ValueError):
                status = int(parts[1])
    return status, auth_server_mod._captured_token, body


def _run_handler_request_http(
    handler_cls: type,
    query: str,
) -> tuple[int | None, str | None, bytes]:
    """One real localhost HTTP round-trip (kept as a single e2e smoke)."""
    auth_server_mod._captured_token = None
    server = HTTPServer(("localhost", 0), handler_cls)
    port = server.server_address[1]
    handled = threading.Event()

    def handle_one() -> None:
        server.handle_request()
        handled.set()

    status: int | None = None
    body = b""
    thread = threading.Thread(target=handle_one)
    try:
        thread.start()
        with urllib.request.urlopen(
            f"http://localhost:{port}/?{query}",
            timeout=5,
        ) as resp:
            status = resp.status
            body = resp.read()
        handled.wait(timeout=5)
    except urllib.error.HTTPError as exc:
        status = exc.code
        with contextlib.suppress(Exception):
            body = exc.read()
        handled.wait(timeout=5)
    finally:
        thread.join(timeout=5)
        server.server_close()
    return status, auth_server_mod._captured_token, body


class TestTokenHandler:
    """Test TokenHandler for OAuth callback processing."""

    @patch("endorlabs.auth_server.fetch_auth_session", return_value=None)
    def test_token_handler_do_get_via_http_request(self, mock_fetch: Mock) -> None:
        """Real HTTP e2e: handler captures token when state matches."""
        _ = mock_fetch
        handler = _make_token_handler(_TEST_STATE)
        status, token, body = _run_handler_request_http(
            handler,
            f"token=xyz-captured&state={_TEST_STATE}",
        )
        assert status == 200
        assert token == "xyz-captured"
        assert b"Authenticated" in body
        assert b"You&#x27;re signed in" in body or b"You're signed in" in body
        assert b"#1aed76" in body
        assert b"xyz-captured" not in body

    @patch("endorlabs.auth_server.fetch_auth_session", return_value=None)
    def test_token_handler_accepts_token_without_state(self, mock_fetch: Mock) -> None:
        """CLI redirect currently returns token only; capture must still work."""
        _ = mock_fetch
        handler = _make_token_handler(_TEST_STATE)
        status, token, _body = _invoke_handler(
            handler,
            "token=cli-redirect-token",
        )
        assert status == 200
        assert token == "cli-redirect-token"

    @patch("endorlabs.auth_server.fetch_auth_session", return_value=None)
    def test_token_handler_decodes_urlencoded_token(self, mock_fetch: Mock) -> None:
        """Token from query string should be URL-decoded."""
        _ = mock_fetch
        handler = _make_token_handler(_TEST_STATE)
        status, token, _body = _invoke_handler(
            handler,
            f"token=abc%2Bdef%3D%3D&state={_TEST_STATE}",
        )
        assert status == 200
        assert token == "abc+def=="

    def test_token_handler_rejects_state_mismatch(self) -> None:
        """Callback with wrong state must not capture token."""
        handler = _make_token_handler(_TEST_STATE)
        status, token, _body = _invoke_handler(
            handler,
            "token=ignored&state=wrong-state",
        )
        assert status == 400
        assert token is None

    def test_token_handler_rejects_multiple_token_values(self) -> None:
        """Ambiguous token query should not capture a token."""
        handler = _make_token_handler(_TEST_STATE)
        _status, token, _body = _invoke_handler(
            handler,
            f"token=first&token=second&state={_TEST_STATE}",
        )
        assert token is None

    @patch("endorlabs.auth_server.fetch_auth_session")
    def test_token_handler_success_page_includes_whoami(
        self,
        mock_fetch: Mock,
    ) -> None:
        """Success page should show identity and TTL without the bearer token."""
        mock_fetch.return_value = {
            "authentication_source": "endor",
            "expiration_time": "2099-01-01T12:00:00Z",
            "tenants": [{"name": "demo"}],
            "user": {
                "meta": {"name": "user@endor.ai@endor"},
                "spec": {"email": "user@endor.ai"},
            },
        }
        handler = _make_token_handler(
            _TEST_STATE,
            environment="endorlabs.com",
            auth_method="sso",
            namespace="demo-tenant",
        )
        status, token, body = _invoke_handler(
            handler,
            f"token=secret-bearer&state={_TEST_STATE}",
        )
        assert status == 200
        assert token == "secret-bearer"
        assert b"Authenticated" in body
        assert b"Identity" in body
        assert b"Namespace" in body
        assert b"demo-tenant" in body
        assert b"Auth type" in body
        assert b"SSO" in body
        assert b"user@endor.ai" in body
        assert b"Token TTL" in body
        assert b"Auth source" not in body
        assert b"secret-bearer" not in body
        mock_fetch.assert_called_once_with(
            "secret-bearer",
            environment="endorlabs.com",
        )


class TestAuthAssets:
    """Vendored marketing backgrounds for localhost auth pages."""

    def test_auth_asset_bytes_loads_whitelisted(self) -> None:
        from endorlabs.auth_server import _auth_asset_bytes

        noise = _auth_asset_bytes("auth-noise.webp")
        assert noise is not None
        assert len(noise) > 1000
        assert _auth_asset_bytes("auth-forest.webp") is None
        assert _auth_asset_bytes("auth-hero-bg.webp") is None
        assert _auth_asset_bytes("../secrets.txt") is None
        assert _auth_asset_bytes("missing.webp") is None

    def test_token_handler_serves_auth_asset(self) -> None:
        auth_server_mod._captured_token = None
        handler_cls = _make_token_handler(_TEST_STATE)
        request = (
            b"GET /auth-assets/auth-noise.webp HTTP/1.1\r\n"
            b"Host: localhost\r\nConnection: close\r\n\r\n"
        )
        sock = _FakeRequestSocket(request)
        _ = handler_cls(sock, ("127.0.0.1", 0), Mock())
        raw = sock._wfile.getvalue()
        assert raw.startswith((b"HTTP/1.0 200", b"HTTP/1.1 200"))
        _header, _, body = raw.partition(b"\r\n\r\n")
        assert body.startswith(b"RIFF") or len(body) > 100

    def test_success_page_includes_canvas_forest(self) -> None:
        from endorlabs.auth_server import (
            _auth_forest_js,
            _auth_selector_page,
            _success_page,
        )

        assert "EndorForestCanvas" in _auth_forest_js()
        html = _success_page("endorlabs.com").decode("utf-8")
        assert "auth-forest.webp" not in html
        assert "forest-layer" in html
        assert "EndorForestCanvas" in html
        assert "prefers-reduced-motion" in html
        selector = _auth_selector_page("endorlabs.com").decode("utf-8")
        assert "EndorForestCanvas" in selector


class TestSuccessPageSummary:
    """Unit tests for callback whoami summary helpers."""

    def test_session_summary_from_auth_payload(self) -> None:
        from datetime import datetime

        from endorlabs.auth_server import session_summary_from_auth_payload

        summary = session_summary_from_auth_payload(
            {
                "authentication_source": "endor",
                "expiration_time": "2099-01-01T12:00:00Z",
                "tenants": [{"name": "a"}, {"name": "b"}],
                "user": {"spec": {"email": "user@example.com"}},
            },
            now=datetime(2099, 1, 1, 10, 0, tzinfo=UTC),
        )
        assert summary.identity == "user@example.com"
        assert summary.auth_source == "endor"
        assert summary.expires_in_label == "2h 0m"
        assert summary.tenant_count == 2
        assert summary.expiration_time == "2099-01-01 12:00:00 UTC"

    def test_auth_method_label_known_and_aliases(self) -> None:
        from endorlabs.auth_server import auth_method_label

        assert auth_method_label("sso") == "SSO"
        assert auth_method_label("browser") == "Browser"
        assert auth_method_label("azureadv2") == "Microsoft"
        assert auth_method_label(None) is None

    def test_resolve_auth_type_prefers_idp_for_browser_picker(self) -> None:
        from endorlabs.auth_server import _resolve_auth_type_label

        assert _resolve_auth_type_label("browser-auth", "google") == "Google"
        assert _resolve_auth_type_label("sso", "endor") == "SSO"
        assert _resolve_auth_type_label("browser-auth", "endor") == "Browser"


class TestAuthUrlHelpers:
    """URL helper tests."""

    def test_append_query_params_urlencodes_email(self) -> None:
        url = _append_query_params(
            "https://api.endorlabs.com/v1/auth/login",
            {"email": "user+alias@example.com", "redirect": "cli"},
        )
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        assert params["email"] == ["user+alias@example.com"]
        assert params["redirect"] == ["cli"]


class TestGetToken:
    """Test get_token function for browser OAuth flow."""

    def _mock_bind_server(self, mock_bind: Mock) -> Mock:
        mock_server = Mock()
        mock_server.timeout = 20
        mock_server.server_close = Mock()

        def handle_request_side_effect() -> None:
            auth_server_mod._captured_token = "test-bearer-token"

        mock_server.handle_request = Mock(side_effect=handle_request_side_effect)
        mock_bind.return_value = (mock_server, 30000)
        return mock_server

    @pytest.mark.interactive
    @patch("endorlabs.auth_server._bind_callback_server")
    @patch("endorlabs.auth_server.get_browser")
    def test_get_token_success(self, mock_get_browser, mock_bind) -> None:
        """Test successful token retrieval via browser OAuth."""
        auth_server_mod._captured_token = None
        mock_browser = Mock()
        mock_browser.open_new_tab = Mock()
        mock_get_browser.return_value = mock_browser
        mock_server = self._mock_bind_server(mock_bind)

        token = get_token(timeout=20, environment="endorlabs.com", method="admin")

        assert token == "test-bearer-token"
        mock_browser.open_new_tab.assert_called_once()
        auth_url = mock_browser.open_new_tab.call_args[0][0]
        assert auth_url.endswith("/auth-selector")
        mock_server.handle_request.assert_called_once()
        mock_server.server_close.assert_called_once()

    @pytest.mark.interactive
    @patch("endorlabs.auth_server._bind_callback_server")
    @patch("endorlabs.auth_server.get_browser")
    def test_get_token_timeout(self, mock_get_browser, mock_bind) -> None:
        """Test token retrieval timeout."""
        auth_server_mod._captured_token = None
        mock_browser = Mock()
        mock_browser.open_new_tab = Mock()
        mock_get_browser.return_value = mock_browser
        mock_server = Mock()
        mock_server.timeout = 20
        mock_server.handle_request = Mock()
        mock_server.server_close = Mock()
        mock_bind.return_value = (mock_server, 30000)

        token = get_token(timeout=5, environment="endorlabs.com", method="google")

        assert token is None
        mock_server.server_close.assert_called_once()

    @pytest.mark.interactive
    def test_get_token_invalid_method(self) -> None:
        """Test get_token raises ValueError for invalid method."""
        with pytest.raises(ValidationError, match="Unsupported auth method"):
            get_token(method="invalid_method")

    @pytest.mark.interactive
    def test_get_token_email_required(self) -> None:
        """Test get_token requires email for email auth method."""
        with pytest.raises(ValidationError, match="Email address required"):
            get_token(method="email")

    @pytest.mark.interactive
    @patch("endorlabs.auth_server._bind_callback_server")
    @patch("endorlabs.auth_server.get_browser")
    def test_get_token_email_method(self, mock_get_browser, mock_bind) -> None:
        """Test get_token with email method includes encoded email in URL."""
        auth_server_mod._captured_token = None
        mock_browser = Mock()
        mock_browser.open_new_tab = Mock()
        mock_get_browser.return_value = mock_browser
        mock_server = self._mock_bind_server(mock_bind)
        mock_server.handle_request.side_effect = lambda: setattr(
            auth_server_mod, "_captured_token", "email-token"
        )

        token = get_token(
            timeout=20,
            environment="endorlabs.com",
            method="email",
            email="user+alias@example.com",
        )

        assert token == "email-token"
        call_args = mock_browser.open_new_tab.call_args[0][0]
        parsed = urllib.parse.urlparse(call_args)
        params = urllib.parse.parse_qs(parsed.query)
        assert params["email"] == ["user+alias@example.com"]

    def test_auth_methods_defined(self) -> None:
        """Test that all expected auth methods are defined."""
        expected_methods = [
            "sso",
            "google",
            "github",
            "gitlab",
            "azureadv2",
            "email",
        ]
        for method in expected_methods:
            assert method in AUTH_METHODS, f"Auth method '{method}' not defined"
        assert "browser-auth" not in AUTH_METHODS
        assert "admin" not in AUTH_METHODS

    @pytest.mark.interactive
    @patch("endorlabs.auth_server._bind_callback_server")
    def test_get_token_port_in_use(self, mock_bind) -> None:
        """Test get_token handles port already in use error."""
        mock_bind.side_effect = OSError("Address already in use")

        token = get_token(method="google")

        assert token is None

    def test_bind_callback_server_uses_port_range(self) -> None:
        """First free port in the CLI range should bind successfully."""
        server, port = _bind_callback_server("bind-test-state")
        try:
            assert 30000 <= port < 30000 + 10
        finally:
            server.server_close()

    @patch.dict(os.environ, {"CI": "true"}, clear=False)
    def test_get_token_prevents_ci_usage(self) -> None:
        """Test that get_token raises ValueError in CI environments."""
        with pytest.raises(
            ValidationError, match="Browser authentication cannot be used in CI"
        ):
            get_token(method="google")

    @patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}, clear=False)
    def test_get_token_prevents_github_actions_usage(self) -> None:
        """Test that get_token raises ValueError in GitHub Actions."""
        with pytest.raises(
            ValidationError, match="Browser authentication cannot be used in CI"
        ):
            get_token(method="browser-auth")

    @pytest.mark.interactive
    def test_get_token_sso_requires_tenant(self) -> None:
        """SSO mode should require auth_tenant."""
        with pytest.raises(ValidationError, match="Tenant is required for sso"):
            get_token(method="sso")

    def test_get_token_sso_url_includes_tenant(self) -> None:
        """SSO URL template requires an explicit tenant."""
        sso = AUTH_METHODS["sso"].format(
            environment="endorlabs.com",
            tenant="example-tenant",
        )
        assert sso == ("https://api.endorlabs.com/v1/auth/sso?tenant=example-tenant")
