"""
User API for user management.
"""

from typing import Any, Optional

from ..client.smtp_client import SmtpClient
from ..models.user_api_token import UserApiToken

_UNSET: Any = object()


class UserApi:
    """
    API class for user management.
    """

    def __init__(self, client: SmtpClient) -> None:
        """
        Initialize the User API.

        Args:
            client: SMTP client instance
        """
        self.client = client

    async def get_quota(self) -> dict[str, Any]:
        """
        Get user quota information.

        Returns:
            Quota information including current usage and limits
        """
        return await self.client.get("/api/quota")

    async def list_api_tokens(self) -> list[UserApiToken]:
        """
        List the additional API tokens of the authenticated user.

        Secrets are never included, only the identifying prefix.

        Returns:
            API tokens belonging to the authenticated user
        """
        response = await self.client.get("/api/user/api-tokens")
        payload: list[dict[str, Any]] = response.get("data") or []

        tokens: list[UserApiToken] = []
        for item in payload:
            token: UserApiToken = UserApiToken.model_validate(item)
            if "full_domain_access" not in item:
                token.full_domain_access = token.domains is None
            tokens.append(token)

        return tokens

    async def create_api_token(
        self,
        name: str,
        scopes: Optional[list[str]] = None,
        domains: Optional[list[str]] = None,
        expires_at: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Create a new API token.

        The raw secret is returned once, in the ``token`` key of the response.

        Args:
            name: Token name (max 100 characters)
            scopes: Permission scopes. Omit for an unrestricted token.
            domains: Domain allowlist. Omit to allow all of the user's domains.
            expires_at: Optional ISO 8601 expiry timestamp

        Returns:
            Envelope containing ``token`` and the created token under ``data``

        Raises:
            ValueError: If name is empty
        """
        if not name:
            raise ValueError("create_api_token() requires a non-empty name.")

        data: dict[str, Any] = {"name": name}
        if scopes is not None:
            data["scopes"] = scopes
        if domains is not None:
            data["domains"] = domains
        if expires_at is not None:
            data["expires_at"] = expires_at

        return await self.client.post("/api/user/api-tokens", data)

    async def update_api_token_scopes(
        self,
        token_id: int,
        *,
        scopes: Any = _UNSET,
        domains: Any = _UNSET,
    ) -> dict[str, Any]:
        """
        Replace the permission scopes and/or domain allowlist of a token.

        Args:
            token_id: Token ID
            scopes: New permission scopes. None restores unrestricted access; an
                empty list denies every scoped endpoint. Omit to leave unchanged.
            domains: New domain allowlist. None restores all-domains access.
                Omit to leave unchanged.

        Returns:
            Envelope containing the updated token under ``data``

        Raises:
            ValueError: If neither scopes nor domains is supplied, since an empty
                body would silently leave the token unchanged
        """
        data: dict[str, Any] = {}
        if scopes is not _UNSET:
            data["scopes"] = scopes
        if domains is not _UNSET:
            data["domains"] = domains

        if not data:
            raise ValueError(
                "update_api_token_scopes() requires at least one of 'scopes' or "
                "'domains'; an empty body would leave the token unchanged."
            )

        return await self.client.put(
            f"/api/user/api-tokens/{token_id}/scopes",
            data,
        )

    async def regenerate_api_token(self, token_id: int) -> dict[str, Any]:
        """
        Issue a new secret for a token, keeping its name, scopes, domains and expiry.

        The raw secret is returned once, in the ``token`` key of the response.

        Args:
            token_id: Token ID

        Returns:
            Envelope containing ``token`` and the updated token under ``data``
        """
        return await self.client.post(f"/api/user/api-tokens/{token_id}/regenerate")

    async def revoke_api_token(self, token_id: int) -> dict[str, Any]:
        """
        Revoke an API token.

        The record is kept for auditing but the secret stops working immediately.

        Args:
            token_id: Token ID

        Returns:
            Success envelope
        """
        return await self.client.delete(f"/api/user/api-tokens/{token_id}")
