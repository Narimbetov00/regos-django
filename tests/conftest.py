"""Pytest configuration and Django initialization."""

import os
import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="test-secret-key-regos-django",
        ROOT_URLCONF="regos_django.webhooks.urls",
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "regos_django",
        ],
        REGOS={
            "CONNECTED_INTEGRATION_ID": "test_integration_key_12345",
            "BASE_URL": "https://integration.regos.uz",
            "TIMEOUT": 30,
            "RATE_LIMIT_RPS": 10,
            "RATE_LIMIT_BURST": 50,
            "AUTO_RAISE_FOR_ERRORS": True,
        },
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        },
    )
    django.setup()
