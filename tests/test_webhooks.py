import tests.conftest
"""Tests for Webhook view and signal dispatching."""

import json
from django.test import TestCase, RequestFactory
from regos_django.webhooks.views import RegosWebhookView
from regos_django.webhooks.signals import regos_webhook_received


class TestWebhooks(TestCase):

    def setUp(self):
        self.factory = RequestFactory()
        self.signal_received = False
        self.received_kwargs = {}

    def _signal_handler(self, sender, **kwargs):
        self.signal_received = True
        self.received_kwargs = kwargs

    def test_webhook_view_dispatches_signal(self):
        regos_webhook_received.connect(self._signal_handler)
        try:
            payload = {
                "action": "HandleWebhook",
                "event_id": "evt_998877",
                "occurred_at": "2026-10-09T12:00:00Z",
                "connected_integration_id": "test_integration_key_12345",
                "data": {
                    "action": "DocCheque/Add",
                    "data": {"cheque_id": 55, "total": 125000},
                },
            }

            request = self.factory.post(
                "/webhook/",
                data=json.dumps(payload),
                content_type="application/json",
            )
            view = RegosWebhookView.as_view()
            response = view(request)

            self.assertEqual(response.status_code, 200)
            res_data = json.loads(response.content)
            self.assertTrue(res_data.get("ok"))

            # Check signal received
            self.assertTrue(self.signal_received)
            self.assertEqual(self.received_kwargs.get("event_id"), "evt_998877")
            self.assertEqual(self.received_kwargs.get("action"), "DocCheque/Add")
            self.assertEqual(self.received_kwargs.get("data"), {"cheque_id": 55, "total": 125000})
        finally:
            regos_webhook_received.disconnect(self._signal_handler)
