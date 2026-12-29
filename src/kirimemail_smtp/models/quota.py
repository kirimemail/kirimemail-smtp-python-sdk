"""
Quota model for user quota information.
"""

from typing import Optional

from pydantic import BaseModel, Field


class QuotaWindow(BaseModel):
    """An hourly or daily allowance window."""

    limit: int = Field(..., description="Maximum sends in the window")
    used: int = Field(..., description="Sends used in the window")
    remaining: Optional[int] = Field(
        None, description="Sends remaining, or null when unlimited/unconfigured"
    )
    reset_at: str = Field(..., description="ISO 8601 timestamp when the window resets")


class Quota(BaseModel):
    """
    User quota information.
    """

    current_quota: int = Field(
        ..., description="Current available quota (aggregate + update)"
    )
    max_quota: int = Field(..., description="Maximum allowed quota (aggregate limit)")
    usage_percentage: float = Field(
        ...,
        description="Percentage of quota used ((max - current) / max * 100)",
        ge=0,
        le=100,
    )
    billing_mode: Optional[str] = Field(None, description="credit or allowance")
    configured: Optional[bool] = Field(
        None, description="Allowance products only: false when no limits are configured"
    )
    hourly: Optional[QuotaWindow] = Field(
        None, description="Hourly allowance window (allowance products only)"
    )
    daily: Optional[QuotaWindow] = Field(
        None, description="Daily allowance window (allowance products only)"
    )

    @property
    def remaining(self) -> int:
        """Get remaining available quota (same as current_quota)."""
        return self.current_quota

    @property
    def usage(self) -> int:
        """Calculate used quota."""
        return self.max_quota - self.current_quota

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
