"""
Tests for the UserApi class.
"""

import pytest

from kirimemail_smtp.api.user import UserApi
from kirimemail_smtp.models.user_api_token import UserApiToken

SAMPLE_TOKEN = {
    "id": 7,
    "name": "CI deploy key",
    "token_prefix": "ut_a1b2c3",
    "scopes": ["logs:read"],
    "domains": ["example.com"],
    "full_domain_access": False,
    "full_access": False,
    "is_active": True,
    "expires_at": "2027-01-01T00:00:00+00:00",
    "last_used_at": None,
    "available_scopes": ["logs:read", "messages:write"],
}


class TestUserApi:
    """Test cases for UserApi."""

    def test_user_api_init(self, mock_smtp_client):
        """Test UserApi initialization."""
        api = UserApi(mock_smtp_client)

        assert api.client is mock_smtp_client

    @pytest.mark.asyncio
    async def test_get_quota(self, mock_smtp_client):
        """Test getting quota information."""
        mock_smtp_client.get.return_value = {
            "success": True,
            "data": {
                "current_quota": 42,
                "max_quota": 100,
                "usage_percentage": 42.0,
            },
        }

        api = UserApi(mock_smtp_client)
        result = await api.get_quota()

        mock_smtp_client.get.assert_awaited_once_with("/api/quota")
        assert result["data"]["current_quota"] == 42

    @pytest.mark.asyncio
    async def test_list_api_tokens_returns_models(self, mock_smtp_client):
        """Test that tokens are validated into models."""
        mock_smtp_client.get.return_value = {
            "success": True,
            "data": [SAMPLE_TOKEN],
        }

        api = UserApi(mock_smtp_client)
        result = await api.list_api_tokens()

        mock_smtp_client.get.assert_awaited_once_with("/api/user/api-tokens")
        assert len(result) == 1
        assert isinstance(result[0], UserApiToken)
        assert result[0].id == 7
        assert result[0].token_prefix == "ut_a1b2c3"
        assert result[0].scopes == ["logs:read"]
        assert result[0].has_scope("logs:read") is True
        assert result[0].has_scope("messages:write") is False
        assert result[0].allows_domain("example.com") is True
        assert result[0].allows_domain("other.com") is False

    @pytest.mark.asyncio
    async def test_list_api_tokens_empty(self, mock_smtp_client):
        """Test listing tokens for a user without any."""
        mock_smtp_client.get.return_value = {"success": True, "data": []}

        api = UserApi(mock_smtp_client)
        result = await api.list_api_tokens()

        assert result == []

    @pytest.mark.asyncio
    async def test_list_api_tokens_null_scopes_grant_everything(self, mock_smtp_client):
        """Test that a null scope list and allowlist mean unrestricted."""
        token = dict(SAMPLE_TOKEN, scopes=None, domains=None)
        mock_smtp_client.get.return_value = {"success": True, "data": [token]}

        api = UserApi(mock_smtp_client)
        result = await api.list_api_tokens()

        assert result[0].scopes is None
        assert result[0].domains is None
        assert result[0].has_scope("messages:write") is True
        assert result[0].allows_domain("anything.com") is True

    @pytest.mark.asyncio
    async def test_create_api_token_returns_raw_secret(self, mock_smtp_client):
        """Test that the raw secret is exposed once on creation."""
        mock_smtp_client.post.return_value = {
            "success": True,
            "message": "API token created successfully",
            "token": "ut_abc123",
            "data": SAMPLE_TOKEN,
        }

        api = UserApi(mock_smtp_client)
        result = await api.create_api_token(
            name="CI deploy key",
            scopes=["logs:read"],
            domains=["example.com"],
            expires_at="2027-01-01T00:00:00Z",
        )

        mock_smtp_client.post.assert_awaited_once_with(
            "/api/user/api-tokens",
            {
                "name": "CI deploy key",
                "scopes": ["logs:read"],
                "domains": ["example.com"],
                "expires_at": "2027-01-01T00:00:00Z",
            },
        )
        assert result["token"] == "ut_abc123"

    @pytest.mark.asyncio
    async def test_create_api_token_omits_optional_fields(self, mock_smtp_client):
        """Test that optional fields are omitted rather than sent as null."""
        mock_smtp_client.post.return_value = {"success": True, "token": "ut_abc123"}

        api = UserApi(mock_smtp_client)
        await api.create_api_token(name="CI deploy key")

        mock_smtp_client.post.assert_awaited_once_with(
            "/api/user/api-tokens",
            {"name": "CI deploy key"},
        )

    @pytest.mark.asyncio
    async def test_create_api_token_requires_name(self, mock_smtp_client):
        """Test that an empty name is rejected before any request is made."""
        api = UserApi(mock_smtp_client)

        with pytest.raises(ValueError):
            await api.create_api_token(name="")

        mock_smtp_client.post.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_update_scopes_sends_only_provided_keys(self, mock_smtp_client):
        """Test that domains is omitted so the allowlist is left unchanged."""
        mock_smtp_client.put.return_value = {"success": True, "data": SAMPLE_TOKEN}

        api = UserApi(mock_smtp_client)
        await api.update_api_token_scopes(7, scopes=["logs:read", "messages:write"])

        mock_smtp_client.put.assert_awaited_once_with(
            "/api/user/api-tokens/7/scopes",
            {"scopes": ["logs:read", "messages:write"]},
        )

    @pytest.mark.asyncio
    async def test_update_scopes_can_clear_the_allowlist(self, mock_smtp_client):
        """Test that domains=None restores all-domains access."""
        mock_smtp_client.put.return_value = {"success": True, "data": SAMPLE_TOKEN}

        api = UserApi(mock_smtp_client)
        await api.update_api_token_scopes(7, domains=None)

        mock_smtp_client.put.assert_awaited_once_with(
            "/api/user/api-tokens/7/scopes",
            {"domains": None},
        )

    @pytest.mark.asyncio
    async def test_update_scopes_requires_an_option(self, mock_smtp_client):
        """Test that an empty update is rejected instead of silently doing nothing."""
        api = UserApi(mock_smtp_client)

        with pytest.raises(ValueError):
            await api.update_api_token_scopes(7)

        mock_smtp_client.put.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_regenerate_api_token(self, mock_smtp_client):
        """Test that regeneration returns a new secret."""
        mock_smtp_client.post.return_value = {
            "success": True,
            "message": "API token regenerated successfully",
            "token": "ut_newsecret",
            "data": SAMPLE_TOKEN,
        }

        api = UserApi(mock_smtp_client)
        result = await api.regenerate_api_token(7)

        mock_smtp_client.post.assert_awaited_once_with(
            "/api/user/api-tokens/7/regenerate"
        )
        assert result["token"] == "ut_newsecret"

    @pytest.mark.asyncio
    async def test_revoke_api_token(self, mock_smtp_client):
        """Test revoking a token."""
        mock_smtp_client.delete.return_value = {
            "success": True,
            "message": "API token revoked successfully",
        }

        api = UserApi(mock_smtp_client)
        result = await api.revoke_api_token(7)

        mock_smtp_client.delete.assert_awaited_once_with("/api/user/api-tokens/7")
        assert result["success"] is True
