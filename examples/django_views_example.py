"""Example Django views demonstrating regos-django integration in a real project."""

from __future__ import annotations

import json
from django.http import JsonResponse, HttpRequest
from django.views.decorators.http import require_http_methods

from regos_django import regos_client
from regos_django.exceptions import RegosAPIError, RegosRateLimitError


@require_http_methods(["GET"])
def catalog_items_view(request: HttpRequest) -> JsonResponse:
    """Returns items with stock quantity and prices from REGOS."""
    try:
        limit = int(request.GET.get("limit", 20))
        offset = int(request.GET.get("offset", 0))

        # Call Item/GetExt (Extended information with prices and stock)
        response = regos_client.references.item.get_ext({
            "limit": limit,
            "offset": offset,
        })

        items = [item.model_dump() for item in response.result]
        return JsonResponse({
            "ok": True,
            "total": response.total,
            "items": items,
        })

    except RegosRateLimitError as err:
        return JsonResponse({
            "ok": False,
            "error": "Rate limit exceeded. Please try again later.",
            "retry_after": err.retry_after,
        }, status=429)

    except RegosAPIError as err:
        return JsonResponse({
            "ok": False,
            "error": err.description,
            "code": err.code,
        }, status=400)


@require_http_methods(["POST"])
def create_customer_order_view(request: HttpRequest) -> JsonResponse:
    """Creates a new customer delivery order in REGOS via DocOrderDelivery/AddFull."""
    try:
        body = json.loads(request.body.decode("utf-8"))
        customer_id = body.get("customer_id")
        items = body.get("items", [])
        address = body.get("address", "")

        # Official recommended method: AddFull creates the document header and lines in 1 call!
        order_res = regos_client.docs.doc_order_delivery.add_full({
            "retail_customer_id": customer_id,
            "items": items,
            "delivery_address": address,
        })

        return JsonResponse({
            "ok": True,
            "order_id": order_res.new_id,
            "message": "Order successfully created in REGOS",
        })

    except RegosAPIError as err:
        return JsonResponse({
            "ok": False,
            "error": err.description,
            "code": err.code,
        }, status=400)
