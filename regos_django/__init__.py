"""REGOS Django Integration Library."""

from __future__ import annotations

from regos_django.client import (
    AsyncRegosClient,
    RegosClient,
    get_async_regos_client,
    get_regos_client,
    regos_client,
)
from regos_django.conf import regos_settings
from regos_django.exceptions import (
    RegosAPIError,
    RegosAuthError,
    RegosConfigurationError,
    RegosException,
    RegosNetworkError,
    RegosRateLimitError,
)
from regos_django.schemas import models
from regos_django.webhooks.signals import regos_webhook_received

__version__ = "1.0.0"

__all__ = [
    "RegosClient",
    "AsyncRegosClient",
    "regos_client",
    "get_regos_client",
    "get_async_regos_client",
    "regos_settings",
    "regos_webhook_received",
    "models",
    "RegosException",
    "RegosAPIError",
    "RegosRateLimitError",
    "RegosAuthError",
    "RegosNetworkError",
    "RegosConfigurationError",
]
