"""
User API token model.
"""

from typing import Optional

from pydantic import BaseModel, Field


class UserApiToken(BaseModel):
    """
    An additional API token of the authenticated user.

    The secret is only ever returned when the token is created or regenerated;
    this model exposes the prefix so an existing token can be identified.
    """

    id: int = Field(..., description="Token ID")
    name: str = Field(..., description="Human-readable token name")
    token_prefix: str = Field(
        "", description="First characters of the token, for identification only"
    )
    scopes: Optional[list[str]] = Field(
        None, description="Assigned permission scopes; None means unrestricted"
    )
    domains: Optional[list[str]] = Field(
        None, description="Domain allowlist; None means all of the user's domains"
    )
    full_domain_access: bool = Field(
        False, description="True when the token may access all domains"
    )
    full_access: bool = Field(
        False, description="True when the token has unrestricted access"
    )
    is_active: bool = Field(True, description="Whether the token is active")
    expires_at: Optional[str] = Field(
        None, description="Optional expiry timestamp (ISO 8601)"
    )
    last_used_at: Optional[str] = Field(
        None, description="Last time the token was used (ISO 8601)"
    )
    available_scopes: list[str] = Field(
        default_factory=list, description="Every scope that can be assigned"
    )

    def has_scope(self, scope: str) -> bool:
        """
        Check whether the token carries a permission scope.

        A token with ``scopes`` set to None is unrestricted and therefore carries
        every scope.

        Args:
            scope: Canonical scope name, e.g. ``logs:read``

        Returns:
            True when the scope is available to the token
        """
        if self.scopes is None:
            return True
        return scope in self.scopes

    def allows_domain(self, domain: str) -> bool:
        """
        Check whether the token may be used for a domain.

        Args:
            domain: Domain name, e.g. ``example.com``

        Returns:
            True when the domain is allowed
        """
        if self.domains is None:
            return True
        return domain in self.domains

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
