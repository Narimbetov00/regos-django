# regos-django 🚀

[![Python Version](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Django Version](https://img.shields.io/badge/django-3.2%20%7C%204.2%20%7C%205.0%20%7C%206.0-green.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Professional, Enterprise-Ready REGOS ERP & POS Integration Library for Django.**

`regos-django` simplifies interacting with the [REGOS API](https://docs.regos.uz) (Quick Start, REST API, Webhooks, Batch Requests). Built with clean OOP principles and modern Python patterns, it delivers seamless developer experience, strong typing, and rock-solid reliability for enterprise applications.

---

## ✨ Features

- 🎯 **Exceptional Developer Experience (DX):** Configure once in `settings.py` and call `from regos_django import regos_client` anywhere in your project.
- ⚡ **Dual-Mode Transport (Sync & Async):**
  - **Synchronous (Sync):** Ideal for standard Django views, Celery tasks, management commands, and scripts.
  - **Asynchronous (Async):** Fully non-blocking for Django Async views (ASGI) and FastAPI microservices.
- 🏢 **Multi-Store & Multi-Tenant Support:** Manage multiple branches and POS locations with separate integration keys concurrently.
- 🛡️ **Pydantic v2 Strong Typing:** 3,300+ typed schemas generated from the official REGOS Swagger specification with full IDE autocompletion and validation.
- 🛑 **Business Errors as Exceptions:** Automatic conversion of `ok: false` payloads into structured `RegosAPIError` exceptions — no repetitive `if not res.ok:` boilerplate.
- 🚦 **Intelligent Rate Limiting (429 & Burst):** In-memory token-bucket rate limiter, `Retry-After` header parsing, and exponential backoff with jitter.
- 📦 **Batch Requests:** Execute up to 50 interdependent operations in a single HTTP request using `client.batch.run()`.
- 🔔 **Django Webhooks & Signals:** CSRF-exempt webhook endpoint delivering sub-100ms responses with built-in Django signal dispatching.
- 🛠️ **Built-in CLI Management Commands:** Diagnose connectivity and display configuration directly from your terminal.

---

## 📥 Installation

Install the package directly into your virtual environment:

```bash
# Editable install from local source:
pip install -e /path/to/regos-django

# Or directly from a Git repository:
pip install git+https://github.com/your-org/regos-django.git
```

---

## ⚙️ Configuration (`settings.py`)

Add `regos_django` to your `INSTALLED_APPS` and configure your credentials:

```python
# settings.py

INSTALLED_APPS = [
    # ...
    "regos_django",
]

# REGOS API Configuration
REGOS = {
    # Integration Key from REGOS.Online:
    "CONNECTED_INTEGRATION_ID": "your_integration_key_here",
    
    # Base URL (default is https://integration.regos.uz)
    "BASE_URL": "https://integration.regos.uz",
    
    # HTTP Request Timeout in seconds
    "TIMEOUT": 60,
    
    # Rate Limiting (requests per second and burst capacity)
    "RATE_LIMIT_RPS": 2,
    "RATE_LIMIT_BURST": 30,
    
    # Automatically raise RegosAPIError when ok is False
    "AUTO_RAISE_FOR_ERRORS": True,
}
```

> **Environment Variables:** You can also configure the integration key using the `REGOS_CONNECTED_INTEGRATION_ID` environment variable.

---

## 🚀 Usage Guide

### 1. Synchronous Client (Django Views, Services, Celery)

Use the preconfigured `regos_client` singleton directly:

```python
from django.http import JsonResponse, HttpRequest
from regos_django import regos_client
from regos_django.exceptions import RegosAPIError

def catalog_view(request: HttpRequest) -> JsonResponse:
    try:
        # Fetch catalog items with prices and stock quantities (Item/GetExt)
        response = regos_client.references.item.get_ext({
            "limit": 20,
            "offset": 0,
        })
        
        items = [item.model_dump() for item in response.result]
        return JsonResponse({"total": response.total, "items": items})

    except RegosAPIError as err:
        return JsonResponse({"error": err.description, "code": err.code}, status=400)
```

> 💡 **Ergonomic Namespace & Direct Access:** Both `regos_client.references.item.get(...)` and `regos_client.item.get(...)` are supported!

---

### 2. Creating Customer Delivery Orders (`DocOrderDelivery/AddFull`)

In the official REGOS documentation, `DocOrderDelivery/AddFull` is the recommended method to create a complete order (header and lines) in a single API call:

```python
from regos_django import regos_client

def create_order(customer_id: int, order_items: list, address: str) -> int:
    payload = {
        "retail_customer_id": customer_id,
        "items": [
            {"item_id": 105, "quantity": 2, "price": 45000},
            {"item_id": 108, "quantity": 1, "price": 120000},
        ],
        "delivery_address": address,
    }
    
    # Create order in REGOS
    order = regos_client.docs.doc_order_delivery.add_full(payload)
    
    print(f"Order created successfully! REGOS Order ID: {order.new_id}")
    return order.new_id
```

---

### 3. Multi-Branch & Multi-Store Management

If your application manages multiple stores with distinct integration keys:

```python
from regos_django import RegosClient

# Branch 1 Client
branch_1 = RegosClient(connected_integration_id="branch_1_key")
stock_1 = branch_1.references.item.get_quantity({"limit": 50})

# Branch 2 Client
branch_2 = RegosClient(connected_integration_id="branch_2_key")
stock_2 = branch_2.references.item.get_quantity({"limit": 50})
```

---

### 4. Asynchronous Client (Django Async Views / FastAPI)

For high-throughput non-blocking environments:

```python
from django.http import JsonResponse
from regos_django import get_async_regos_client

async def async_stock_view(request):
    async with get_async_regos_client() as client:
        result = await client.references.item.get_quantity({"limit": 10})
        return JsonResponse({"stock": [item.model_dump() for item in result.result]})
```

---

### 5. Batch Requests (Up to 50 operations)

Execute multiple commands in a single network round-trip:

```python
from regos_django import regos_client

response = regos_client.batch.run({
    "operations": [
        {"path": "Item/Get", "data": {"limit": 5}},
        {"path": "Currency/Get", "data": {}},
    ]
})

print("Batch responses:", response.result)
```

---

### 6. Webhooks & Django Signals

Receive asynchronous events from REGOS (order updates, receipts, inventory movements) with automatic signal routing.

#### 1. Include webhook route in your `urls.py`:
```python
# urls.py
from django.urls import path, include

urlpatterns = [
    # ...
    path("regos/", include("regos_django.webhooks.urls")),
]
```
Your webhook URL in REGOS will be: `https://yourdomain.com/regos/webhook/`.

#### 2. Connect a Signal Receiver:
```python
# receivers.py or apps.py
from django.dispatch import receiver
from regos_django.webhooks.signals import regos_webhook_received

@receiver(regos_webhook_received)
def handle_regos_webhook(sender, event_id, action, data, raw_payload, **kwargs):
    print(f"Received REGOS Event: {action} (Event ID: {event_id})")

    if action == "DocCheque/Add":
        cheque_id = data.get("cheque_id")
        # Handle receipt event...
        
    elif action == "DocOrderDelivery/SetStatus":
        order_id = data.get("doc_id")
        status = data.get("status")
        # Update order status in your database...
```

---

### 7. Structured Exception Handling

```python
from regos_django import regos_client
from regos_django.exceptions import (
    RegosAPIError,
    RegosRateLimitError,
    RegosAuthError,
    RegosNetworkError,
)

try:
    regos_client.docs.doc_order_delivery.add_full(...)

except RegosRateLimitError as err:
    print(f"Rate limit exceeded. Retry after {err.retry_after} seconds.")

except RegosAPIError as err:
    print(f"REGOS Business Error [{err.code}]: {err.description}")

except RegosAuthError:
    print("Authentication failed. Please verify your integration key.")

except RegosNetworkError as err:
    print(f"Network transport error: {err}")
```

---

## 🛠️ CLI Management Commands

### Check Connectivity & Ping:
```bash
python manage.py regos_ping
```
Output:
```
Connecting to REGOS API (https://integration.regos.uz)...
Integration Key: your_k...here
✓ REGOS API Connection Successful! (Latency: 145.2ms)
```

### Inspect Configuration:
```bash
python manage.py regos_info
```

---

## 📂 Project Architecture

```
regos-django/
├── regos_django/
│   ├── __init__.py           # Primary exports (regos_client, RegosClient, exceptions)
│   ├── apps.py               # Django AppConfig
│   ├── conf.py               # Django settings.REGOS wrapper & defaults
│   ├── exceptions.py         # Exception hierarchy
│   ├── client.py             # Client facades (RegosClient & AsyncRegosClient)
│   ├── transport/
│   │   ├── base.py           # Universal URL builder, headers & gzip handling
│   │   ├── sync_transport.py # Synchronous httpx transport
│   │   ├── async_transport.py# Asynchronous httpx transport
│   │   └── rate_limiter.py   # Token-bucket rate limiter
│   ├── schemas/
│   │   ├── base.py           # API response envelopes
│   │   └── models.py         # 3,300+ Pydantic v2 schemas
│   ├── services/             # 160+ Domain services
│   │   ├── references/       # Item, Barcode, Partner, Stock, Firm, Unit...
│   │   ├── docs/             # DocOrderDelivery, DocPurchase, DocCheque, DocInvoice...
│   │   ├── crm/              # Deals, Clients, Channels...
│   │   └── batch.py          # Batch service
│   ├── webhooks/
│   │   ├── views.py          # Sub-100ms CSRF-exempt Webhook View
│   │   ├── signals.py        # regos_webhook_received signal
│   │   └── urls.py           # URL patterns
│   └── management/
│       └── commands/
│           ├── regos_ping.py # regos_ping command
│           └── regos_info.py # regos_info command
└── tests/                    # 100% passing automated test suite
```

---

## 🧪 Testing

Run tests with `pytest`:

```bash
pytest tests/
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
