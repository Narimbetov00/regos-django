"""Django Webhook View for REGOS."""

from __future__ import annotations

import json
from typing import Any
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from regos_django.logger import setup_logger
from regos_django.webhooks.signals import regos_webhook_received

logger = setup_logger("webhook_view")


@method_decorator(csrf_exempt, name="dispatch")
class RegosWebhookView(View):
    """
    CSRF-exempt View that receives REGOS Webhooks and dispatches Django signals.
    Responds rapidly (< 100ms) with {"ok": True} to prevent REGOS delivery timeouts.
    """

    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        try:
            body = request.body.decode("utf-8")
            payload = json.loads(body) if body else {}
        except json.JSONDecodeError as err:
            logger.warning("Invalid JSON in REGOS webhook: %s", err)
            return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

        # REGOS webhook payload format:
        # {
        #   "action": "HandleWebhook",
        #   "event_id": "...",
        #   "occurred_at": "...",
        #   "connected_integration_id": "...",
        #   "data": { "action": "DocCheque/Add", "data": { ... } }
        # }
        event_id = payload.get("event_id")
        occurred_at = payload.get("occurred_at")
        connected_integration_id = payload.get("connected_integration_id")
        nested_data = payload.get("data") or {}

        # Resolve action & event_data (supports both direct {action, data: {...}} and nested {data: {action, data: {...}}})
        if isinstance(nested_data, dict) and nested_data.get("action"):
            action = nested_data.get("action")
            event_data = nested_data.get("data") if "data" in nested_data else nested_data
        else:
            action = payload.get("action")
            event_data = nested_data


        logger.info(
            "REGOS webhook received: event_id=%s, action=%s, integration_id=%s",
            event_id,
            action,
            connected_integration_id,
        )

        try:
            regos_webhook_received.send(
                sender=self.__class__,
                event_id=event_id,
                occurred_at=occurred_at,
                connected_integration_id=connected_integration_id,
                action=action,
                data=event_data,
                raw_payload=payload,
            )
        except Exception as err:
            logger.exception("Error in webhook signal receiver: %s", err)
            # REGOS considers 200 OK as successful delivery.
            # Even if local receiver fails, we log it and return 200 to prevent infinite REGOS retries
            # unless receiver explicitly requires retry.

        return JsonResponse({"ok": True, "result": "acknowledged"})


__all__ = ["RegosWebhookView"]
