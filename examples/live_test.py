"""Live verification script to test REGOS integration in this repository."""

from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from regos_django import RegosClient
from regos_django.exceptions import RegosAPIError, RegosException


def print_step(title: str):
    print(f"\n\033[1;34m▶ {title}\033[0m")


def print_success(msg: str):
    print(f"\033[1;32m  ✓ {msg}\033[0m")


def print_fail(msg: str):
    print(f"\033[1;31m  ✗ {msg}\033[0m")


def print_info(msg: str):
    print(f"\033[0;36m  ℹ {msg}\033[0m")


def test_integration(key: str):
    print("\n" + "=" * 60)
    print("      REGOS INTEGRATION LIVE VERIFICATION TEST")
    print("=" * 60)
    print_info(f"Target Integration Key: {key[:6]}...{key[-4:] if len(key) > 10 else '***'}")
    print_info(f"Endpoint URL: https://integration.regos.uz/gateway/out/{key}/v1/")

    client = RegosClient(connected_integration_id=key)

    # Step 1: Connectivity & Ping
    print_step("Step 1: Testing Connection & Authentication (Ping)...")
    start = time.perf_counter()
    try:
        ping_res = client.ping()
        latency = (time.perf_counter() - start) * 1000.0
        print_success(f"Connection OK! Latency: {latency:.1f}ms")
        print_info(f"Server response: {ping_res}")
    except RegosAPIError as err:
        print_fail(f"REGOS returned business error [{err.code}]: {err.description}")
        print_info("Note: Verify that the integration key is active in REGOS.Online.")
        return
    except Exception as err:
        print_fail(f"Connection failed: {err}")
        return

    # Step 2: References / Items
    print_step("Step 2: Fetching Catalog Items (Item/Get)...")
    try:
        items_res = client.references.item.get({"limit": 5})
        items = getattr(items_res, "result", []) or []
        print_success(f"Successfully retrieved {len(items)} items!")
        for item in items:
            name = getattr(item, "name", "Unknown")
            code = getattr(item, "code", "-")
            item_id = getattr(item, "id", "-")
            print(f"      • [{item_id}] {name} (code: {code})")
    except Exception as err:
        print_fail(f"Failed to fetch items: {err}")

    # Step 3: Stock Quantities
    print_step("Step 3: Checking Item Stock Quantities (Item/GetQuantity)...")
    try:
        qty_res = client.references.item.get_quantity({"limit": 5})
        quantities = getattr(qty_res, "result", []) or []
        print_success(f"Stock quantities retrieved for {len(quantities)} records.")
    except Exception as err:
        print_fail(f"Failed to fetch quantities: {err}")

    # Step 4: Batch Request
    print_step("Step 4: Testing Batch Operations (Batch/Run)...")
    try:
        batch_res = client.batch.run({
            "operations": [
                {"path": "Item/Get", "data": {"limit": 1}},
                {"path": "Currency/Get", "data": {}},
            ]
        })
        print_success("Batch execution succeeded!")
    except Exception as err:
        print_fail(f"Batch request note: {err}")

    print("\n" + "=" * 60)
    print("\033[1;32m      ALL INTEGRATION CHECKS COMPLETED!\033[0m")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    test_key = sys.argv[1] if len(sys.argv) > 1 else os.getenv("REGOS_CONNECTED_INTEGRATION_ID")
    if not test_key:
        print("\n\033[1;33mNotice: No integration key provided!\033[0m")
        print("Please provide your key as an argument:")
        print("  python examples/live_test.py <YOUR_INTEGRATION_KEY>")
        print("or via environment variable:")
        print("  export REGOS_CONNECTED_INTEGRATION_ID=<YOUR_KEY>")
        print("  python examples/live_test.py\n")
        # Fallback placeholder to demonstrate validation
        test_key = "your_integration_key_here"
        print(f"Testing with sample placeholder key: {test_key}...\n")

    test_integration(test_key)
