"""Management command to display current REGOS configuration."""

from __future__ import annotations

from typing import Any
from django.core.management.base import BaseCommand

from regos_django.conf import regos_settings


class Command(BaseCommand):
    help = "Displays the current REGOS configuration from Django settings."

    def handle(self, *args: Any, **options: Any) -> None:
        key = regos_settings.connected_integration_id
        masked_key = f"{key[:6]}...{key[-4:]}" if len(key) > 10 else ("(not configured)" if not key else "***")

        self.stdout.write(self.style.MIGRATE_HEADING("=== REGOS Django Configuration ==="))
        self.stdout.write(f"Connected Integration ID : {masked_key}")
        self.stdout.write(f"Base URL                 : {regos_settings.base_url}")
        self.stdout.write(f"Request Timeout          : {regos_settings.timeout}s")
        self.stdout.write(f"Rate Limit (RPS)         : {regos_settings.rate_limit_rps} req/sec")
        self.stdout.write(f"Rate Limit Burst         : {regos_settings.rate_limit_burst}")
        self.stdout.write(f"Max Retries              : {regos_settings.max_retries}")
        self.stdout.write(f"Auto-Raise API Errors    : {regos_settings.auto_raise_for_errors}")
        self.stdout.write(f"SSL Verification         : {regos_settings.verify_ssl}")
        self.stdout.write(self.style.MIGRATE_HEADING("=================================="))
