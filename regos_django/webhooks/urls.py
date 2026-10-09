"""URL patterns for REGOS webhooks."""

from __future__ import annotations

from django.urls import path
from regos_django.webhooks.views import RegosWebhookView

app_name = "regos_django"

urlpatterns = [
    path("webhook/", RegosWebhookView.as_view(), name="regos_webhook"),
]
