"""Webhooks package for regos_django."""

from __future__ import annotations

from regos_django.webhooks.signals import regos_webhook_received
from regos_django.webhooks.views import RegosWebhookView

__all__ = ["regos_webhook_received", "RegosWebhookView"]
