"""Configuration handler for regos_django."""

from __future__ import annotations

import os
from typing import Any, Optional
from django.conf import settings
from regos_django.exceptions import RegosConfigurationError


DEFAULT_CONFIG: dict[str, Any] = {
    "CONNECTED_INTEGRATION_ID": "",
    "INTEGRATION_KEY": "",
    "BASE_URL": "https://integration.regos.uz",
    "BEARER_TOKEN": "",
    "OAUTH_CLIENT_ID": "",
    "OAUTH_SECRET": "",
    "OAUTH_ENDPOINT": "",
    "TIMEOUT": 60,
    "RATE_LIMIT_RPS": 2,
    "RATE_LIMIT_BURST": 30,
    "RATE_LIMIT_RETRY_ATTEMPTS": 3,
    "RATE_LIMIT_BASE_DELAY_SEC": 1.0,
    "RATE_LIMIT_MAX_DELAY_SEC": 30.0,
    "AUTO_RAISE_FOR_ERRORS": True,
    "VERIFY_SSL": True,
}


class RegosSettings:
    """Proxy object for REGOS configuration in Django settings."""

    def __init__(self, prefix: str = "REGOS") -> None:
        self.prefix = prefix

    def _get_raw(self) -> dict[str, Any]:
        if not settings.configured:
            return {}
        return getattr(settings, self.prefix, {}) or {}

    def get(self, key: str, default: Any = None) -> Any:
        raw = self._get_raw()
        if key in raw:
            return raw[key]
        if key in DEFAULT_CONFIG:
            return DEFAULT_CONFIG[key]
        return default

    @property
    def connected_integration_id(self) -> str:
        """Returns the configured integration ID / key."""
        raw = self._get_raw()
        val = raw.get("CONNECTED_INTEGRATION_ID") or raw.get("INTEGRATION_KEY")
        if not val:
            val = os.getenv("REGOS_CONNECTED_INTEGRATION_ID") or os.getenv("REGOS_INTEGRATION_KEY")
        return str(val or "").strip()

    @property
    def base_url(self) -> str:
        url = self.get("BASE_URL") or os.getenv("REGOS_BASE_URL") or DEFAULT_CONFIG["BASE_URL"]
        return str(url).rstrip("/")

    @property
    def bearer_token(self) -> str:
        val = self.get("BEARER_TOKEN") or os.getenv("REGOS_BEARER_TOKEN")
        return str(val or "").strip()

    @property
    def timeout(self) -> int:
        return int(self.get("TIMEOUT", DEFAULT_CONFIG["TIMEOUT"]))

    @property
    def rate_limit_rps(self) -> int:
        return int(self.get("RATE_LIMIT_RPS", DEFAULT_CONFIG["RATE_LIMIT_RPS"]))

    @property
    def rate_limit_burst(self) -> int:
        return int(self.get("RATE_LIMIT_BURST", DEFAULT_CONFIG["RATE_LIMIT_BURST"]))

    @property
    def max_retries(self) -> int:
        return int(self.get("RATE_LIMIT_RETRY_ATTEMPTS", DEFAULT_CONFIG["RATE_LIMIT_RETRY_ATTEMPTS"]))

    @property
    def auto_raise_for_errors(self) -> bool:
        return bool(self.get("AUTO_RAISE_FOR_ERRORS", DEFAULT_CONFIG["AUTO_RAISE_FOR_ERRORS"]))

    @property
    def verify_ssl(self) -> bool:
        return bool(self.get("VERIFY_SSL", DEFAULT_CONFIG["VERIFY_SSL"]))

    def validate(self) -> None:
        """Validates that essential settings are present."""
        if not self.connected_integration_id:
            raise RegosConfigurationError(
                "REGOS configuration error: 'CONNECTED_INTEGRATION_ID' (or 'INTEGRATION_KEY') "
                "is not set in Django settings.REGOS or environment variables."
            )


regos_settings = RegosSettings()

__all__ = ["regos_settings", "RegosSettings", "DEFAULT_CONFIG"]
