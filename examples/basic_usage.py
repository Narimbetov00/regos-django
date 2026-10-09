"""Basic usage example for regos-django (both Sync & Async)."""

from __future__ import annotations

import os
import sys

# Ensure regos_django is on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from regos_django import RegosClient, get_async_regos_client
from regos_django.exceptions import RegosAPIError, RegosException


def run_sync_example(integration_key: str):
    print("\n--- 1. Sync RegosClient Example ---")
    client = RegosClient(connected_integration_id=integration_key)

    try:
        # A) Testing Ping
        print("Checking connection (ping)...")
        ping_res = client.ping()
        print("Ping result:", ping_res)

        # B) Getting Items (Item/Get)
        print("\nFetching items (Item/Get)...")
        items_res = client.references.item.get({"limit": 5})
        print(f"Items fetched: {len(items_res.result)} items found")
        for item in items_res.result:
            print(f" - ID: {item.id}, Name: {item.name}, Code: {getattr(item, 'code', '-')}")

    except RegosAPIError as err:
        print(f"REGOS Business Error [{err.code}]: {err.description}")
    except RegosException as err:
        print(f"REGOS Exception: {err}")


async def run_async_example(integration_key: str):
    print("\n--- 2. Async AsyncRegosClient Example ---")
    async with get_async_regos_client(connected_integration_id=integration_key) as client:
        try:
            print("Checking async ping...")
            ping_res = await client.ping()
            print("Async Ping result:", ping_res)

            print("\nFetching stock quantities (Item/GetQuantity)...")
            qty_res = await client.references.item.get_quantity({"limit": 5})
            print(f"Quantities count: {len(qty_res.result)}")
        except RegosAPIError as err:
            print(f"Async REGOS Error [{err.code}]: {err.description}")


if __name__ == "__main__":
    import asyncio

    # Use key from environment or default placeholder
    key = os.getenv("REGOS_CONNECTED_INTEGRATION_ID", "your_integration_key_here")
    print(f"Using integration key: {key[:6]}...{key[-4:] if len(key) > 10 else '***'}")

    run_sync_example(key)
    asyncio.run(run_async_example(key))
