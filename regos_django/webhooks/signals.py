"""Django Signals for REGOS Webhooks."""

from __future__ import annotations

import django.dispatch

# Signal fired when a webhook is received from REGOS.
# Args sent with signal:
# - event_id: str | None
# - occurred_at: str | None
# - connected_integration_id: str | None
# - action: str | None
# - data: dict | Any
# - raw_payload: dict
regos_webhook_received = django.dispatch.Signal()

__all__ = ["regos_webhook_received"]
