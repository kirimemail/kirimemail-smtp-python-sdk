"""
Domain API key model.
"""

from typing import Optional

from pydantic import BaseModel, Field


class DomainApiKey(BaseModel):
    """
    Status of the API key configured for a domain.

    The secret itself is only ever returned when the key is generated; this
    model exposes the prefix so an existing key can be identified.
    """

    has_key: bool = Field(False, description="Whether a domain API key is configured")
    api_key_prefix: Optional[str] = Field(
        None, description="First 8 characters of the API key, for identification only"
    )
    api_scopes: Optional[list[str]] = Field(
        None,
        description="Assigned permission scopes; None means unrestricted (legacy full access)",
    )
    full_access: bool = Field(
        False, description="True when the key has unrestricted access (null scopes)"
    )
    available_scopes: list[str] = Field(
        default_factory=list, description="Every scope that can be assigned"
    )

    def has_scope(self, scope: str) -> bool:
        """
        Check whether the key carries a permission scope.

        A key with ``api_scopes`` set to None is unrestricted and therefore
        carries every scope.

        Args:
            scope: Canonical scope name, e.g. ``logs:read``

        Returns:
            True when the scope is available to the key
        """
        if self.api_scopes is None:
            return True
        return scope in self.api_scopes

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
