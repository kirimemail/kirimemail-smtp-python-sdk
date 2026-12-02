"""
Domain API key management.
"""

from typing import Any, Optional

from ..client.smtp_client import SmtpClient
from ..models.domain_api_key import DomainApiKey


class ApiKeysApi:
    """
    API class for managing the API key configured for a domain.

    The secret is only ever returned by :meth:`create_api_key`; store it
    securely, it cannot be retrieved afterwards.
    """

    def __init__(self, client: SmtpClient) -> None:
        """
        Initialize the API keys API.

        Args:
            client: SMTP client instance
        """
        self.client = client

    async def get_api_key(self, domain: str) -> DomainApiKey:
        """
        Get the API key status of a domain (never returns the secret).

        Args:
            domain: Domain name

        Returns:
            Key status including the identifying prefix and assigned scopes
        """
        response = await self.client.get(f"/api/domains/{domain}/api-key")
        payload: dict[str, Any] = response.get("data") or {}

        key: DomainApiKey = DomainApiKey.model_validate(payload)
        if "full_access" not in payload:
            key.full_access = key.api_scopes is None

        return key

    async def create_api_key(
        self,
        domain: str,
        scopes: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """
        Generate a new API key for a domain.

        The secret is returned once, in the ``api_secret`` key of the response.

        Args:
            domain: Domain name
            scopes: Permission scopes (e.g. ``["logs:read"]``). Omit or pass
                None for the legacy unrestricted key.

        Returns:
            Envelope containing ``api_key``, ``api_secret`` and ``api_scopes``
        """
        data: dict[str, Any] = {}
        if scopes is not None:
            data["scopes"] = scopes

        return await self.client.post(f"/api/domains/{domain}/api-key", data)

    async def update_api_key_scopes(
        self,
        domain: str,
        scopes: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """
        Replace the permission scopes of the domain API key.

        Passing None restores unrestricted access, while an empty list denies
        every scoped endpoint and keeps the key valid for authentication.

        Args:
            domain: Domain name
            scopes: New permission scopes, or None for unrestricted access

        Returns:
            Envelope containing the resulting ``api_scopes``
        """
        return await self.client.put(
            f"/api/domains/{domain}/api-key/scopes",
            {"scopes": scopes},
        )

    async def revoke_api_key(self, domain: str) -> dict[str, Any]:
        """
        Revoke the API key of a domain.

        Args:
            domain: Domain name

        Returns:
            Success envelope
        """
        return await self.client.delete(f"/api/domains/{domain}/api-key")
