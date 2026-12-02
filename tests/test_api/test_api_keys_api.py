"""
Tests for the ApiKeysApi class.
"""

import pytest

from kirimemail_smtp.api.api_keys import ApiKeysApi
from kirimemail_smtp.models.domain_api_key import DomainApiKey


class TestApiKeysApi:
    """Test cases for ApiKeysApi."""

    def test_api_keys_api_init(self, mock_smtp_client):
        """Test ApiKeysApi initialization."""
        api = ApiKeysApi(mock_smtp_client)

        assert api.client is mock_smtp_client

    @pytest.mark.asyncio
    async def test_get_api_key_returns_model(self, mock_smtp_client):
        """Test that key status is validated into a model."""
        mock_smtp_client.get.return_value = {
            "success": True,
            "data": {
                "has_key": True,
                "api_key_prefix": "key_a1b2",
                "api_scopes": ["logs:read"],
                "full_access": False,
                "available_scopes": ["messages:write", "logs:read"],
            },
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.get_api_key("example.com")

        mock_smtp_client.get.assert_awaited_once_with(
            "/api/domains/example.com/api-key"
        )
        assert isinstance(result, DomainApiKey)
        assert result.has_key is True
        assert result.api_key_prefix == "key_a1b2"
        assert result.api_scopes == ["logs:read"]
        assert result.full_access is False
        assert result.has_scope("logs:read") is True
        assert result.has_scope("messages:write") is False

    @pytest.mark.asyncio
    async def test_get_api_key_null_scopes_means_unrestricted(self, mock_smtp_client):
        """Test that null scopes grant every scope."""
        mock_smtp_client.get.return_value = {
            "success": True,
            "data": {
                "has_key": False,
                "api_key_prefix": None,
                "api_scopes": None,
                "available_scopes": ["messages:write"],
            },
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.get_api_key("example.com")

        assert result.has_key is False
        assert result.api_key_prefix is None
        assert result.api_scopes is None
        # full_access is derived from a null scope list when the API omits it
        assert result.full_access is True
        assert result.has_scope("messages:write") is True

    @pytest.mark.asyncio
    async def test_get_api_key_handles_missing_data(self, mock_smtp_client):
        """Test that an empty payload does not raise a validation error."""
        mock_smtp_client.get.return_value = {"success": True}

        api = ApiKeysApi(mock_smtp_client)
        result = await api.get_api_key("example.com")

        assert result.has_key is False
        assert result.available_scopes == []

    @pytest.mark.asyncio
    async def test_create_api_key_passes_scopes(self, mock_smtp_client):
        """Test that scopes are forwarded when generating a key."""
        mock_smtp_client.post.return_value = {
            "success": True,
            "message": "API key generated successfully",
            "api_key": "key_abc",
            "api_secret": "s3cret",
            "api_scopes": ["messages:write"],
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.create_api_key("example.com", ["messages:write"])

        mock_smtp_client.post.assert_awaited_once_with(
            "/api/domains/example.com/api-key",
            {"scopes": ["messages:write"]},
        )
        assert result["api_key"] == "key_abc"
        assert result["api_secret"] == "s3cret"
        assert result["api_scopes"] == ["messages:write"]

    @pytest.mark.asyncio
    async def test_create_api_key_omits_scopes_when_unset(self, mock_smtp_client):
        """Test that omitting scopes sends an empty body, keeping the legacy key."""
        mock_smtp_client.post.return_value = {
            "success": True,
            "api_key": "key_abc",
            "api_secret": "s3cret",
            "api_scopes": None,
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.create_api_key("example.com")

        mock_smtp_client.post.assert_awaited_once_with(
            "/api/domains/example.com/api-key",
            {},
        )
        assert result["api_scopes"] is None

    @pytest.mark.asyncio
    async def test_update_api_key_scopes_sends_empty_list_to_deny(
        self, mock_smtp_client
    ):
        """Test that an empty list denies every scoped endpoint."""
        mock_smtp_client.put.return_value = {
            "success": True,
            "message": "API key scopes updated successfully",
            "api_scopes": [],
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.update_api_key_scopes("example.com", [])

        mock_smtp_client.put.assert_awaited_once_with(
            "/api/domains/example.com/api-key/scopes",
            {"scopes": []},
        )
        assert result["api_scopes"] == []

    @pytest.mark.asyncio
    async def test_update_api_key_scopes_null_restores_unrestricted(
        self, mock_smtp_client
    ):
        """Test that None restores the legacy unrestricted key."""
        mock_smtp_client.put.return_value = {
            "success": True,
            "api_scopes": None,
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.update_api_key_scopes("example.com")

        mock_smtp_client.put.assert_awaited_once_with(
            "/api/domains/example.com/api-key/scopes",
            {"scopes": None},
        )
        assert result["api_scopes"] is None

    @pytest.mark.asyncio
    async def test_revoke_api_key(self, mock_smtp_client):
        """Test revoking the key."""
        mock_smtp_client.delete.return_value = {
            "success": True,
            "message": "API key revoked successfully",
        }

        api = ApiKeysApi(mock_smtp_client)
        result = await api.revoke_api_key("example.com")

        mock_smtp_client.delete.assert_awaited_once_with(
            "/api/domains/example.com/api-key"
        )
        assert result["success"] is True
        assert result["message"] == "API key revoked successfully"
