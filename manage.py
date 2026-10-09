#!/usr/bin/env python
"""Django's command-line utility for administrative tasks and testing regos-django."""

import os
import sys
import django
from django.conf import settings

def main():
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="regos-django-local-development-secret-key",
            ROOT_URLCONF="regos_django.webhooks.urls",
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "regos_django",
            ],
            REGOS={
                "CONNECTED_INTEGRATION_ID": os.getenv("REGOS_CONNECTED_INTEGRATION_ID", ""),
                "BASE_URL": os.getenv("REGOS_BASE_URL", "https://integration.regos.uz"),
                "TIMEOUT": 60,
                "RATE_LIMIT_RPS": 2,
                "RATE_LIMIT_BURST": 30,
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

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
