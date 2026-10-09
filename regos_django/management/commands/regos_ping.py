"""Management command to test REGOS API connectivity."""

from __future__ import annotations

import time
from typing import Any
from django.core.management.base import BaseCommand, CommandError

from regos_django.client import RegosClient
from regos_django.conf import regos_settings


class Command(BaseCommand):
    help = "Tests connectivity to REGOS API using the configured integration key."

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument(
            "--key",
            type=str,
            help="Optional integration key to test instead of settings.REGOS",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        key = options.get("key") or regos_settings.connected_integration_id
        if not key:
            raise CommandError(
                "No integration key found! Configure settings.REGOS['CONNECTED_INTEGRATION_ID'] "
                "or pass --key <YOUR_KEY>."
            )

        self.stdout.write(f"Connecting to REGOS API ({regos_settings.base_url})...")
        self.stdout.write(f"Integration Key: {key[:6]}...{key[-4:] if len(key) > 10 else '***'}")

        client = RegosClient(connected_integration_id=key)
        start_time = time.perf_counter()
        try:
            res = client.ping()
            latency = (time.perf_counter() - start_time) * 1000.0
            self.stdout.write(
                self.style.SUCCESS(
                    f"✓ REGOS API Connection Successful! (Latency: {latency:.1f}ms)\n"
                    f"Response: {res}"
                )
            )
        except Exception as err:
            self.stdout.write(
                self.style.ERROR(f"✗ Failed to connect to REGOS API: {err}")
            )
            raise CommandError(f"REGOS Ping Failed: {err}") from err
