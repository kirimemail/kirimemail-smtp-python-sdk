"""
Data models for Kirim.Email SMTP API.
"""

from .credential import Credential
from .domain import Domain
from .domain_api_key import DomainApiKey
from .email_validation_batch_result import EmailValidationBatchResult
from .email_validation_result import EmailValidationResult
from .log_entry import LogEntry
from .pagination import Pagination
from .quota import Quota
from .suppression import Suppression
from .user_api_token import UserApiToken
from .webhook import Webhook

__all__ = [
    "Credential",
    "Domain",
    "DomainApiKey",
    "EmailValidationBatchResult",
    "EmailValidationResult",
    "LogEntry",
    "Pagination",
    "Quota",
    "Suppression",
    "UserApiToken",
    "Webhook",
]
