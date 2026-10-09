"""Exceptions for regos_django."""

from __future__ import annotations

from typing import Any, Optional


class RegosException(Exception):
    """Base exception for all REGOS errors."""

    def __init__(self, message: str = "", *args: Any) -> None:
        super().__init__(message, *args)
        self.message = message


class RegosConfigurationError(RegosException):
    """Raised when REGOS configuration in Django settings is invalid or missing."""


class RegosNetworkError(RegosException):
    """Raised when an HTTP connection, DNS, or timeout error occurs."""


class RegosAuthError(RegosException):
    """Raised when authentication with REGOS fails (401 Unauthorized or invalid token)."""


class RegosRateLimitError(RegosException):
    """Raised when rate limits (HTTP 429) are exceeded after max retries."""

    def __init__(
        self,
        message: str = "REGOS API rate limit exceeded",
        retry_after: Optional[float] = None,
        *args: Any,
    ) -> None:
        super().__init__(message, *args)
        self.retry_after = retry_after


class RegosAPIError(RegosException):
    """
    Raised when REGOS returns a business error (e.g. ok=False or error payload).
    
    Attributes:
        code: REGOS error code integer (e.g., 1001, 1002...)
        description: Description of the business error.
        raw_response: Full deserialized response dictionary.
    """

    def __init__(
        self,
        code: int,
        description: str,
        raw_response: Optional[dict[str, Any]] = None,
    ) -> None:
        message = f"REGOS API Error [Code {code}]: {description}"
        super().__init__(message)
        self.code = code
        self.description = description
        self.raw_response = raw_response or {}


__all__ = [
    "RegosException",
    "RegosConfigurationError",
    "RegosNetworkError",
    "RegosAuthError",
    "RegosRateLimitError",
    "RegosAPIError",
]
