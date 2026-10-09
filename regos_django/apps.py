"""Django AppConfig for regos_django."""

from __future__ import annotations

from django.apps import AppConfig


class RegosDjangoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "regos_django"
    verbose_name = "REGOS Django Integration"

    def ready(self) -> None:
        """Executed when Django starts."""
        pass
