"""Rate limiters (Sync & Async) for REGOS requests."""

from __future__ import annotations

import asyncio
import threading
import time
from typing import Dict


class SyncTokenBucket:
    """Thread-safe synchronous token-bucket rate limiter."""

    def __init__(self, rate_per_sec: float, capacity: int) -> None:
        self.rate = float(rate_per_sec)
        self.capacity = int(capacity)
        self.tokens = float(capacity)
        self.updated_at = time.monotonic()
        self._lock = threading.Lock()

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self.updated_at
        if elapsed <= 0:
            return
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        self.updated_at = now

    def acquire(self, n: float = 1.0) -> None:
        """Wait until n tokens are available and deduct them."""
        while True:
            with self._lock:
                self._refill()
                if self.tokens >= n:
                    self.tokens -= n
                    return
                need = (n - self.tokens) / self.rate
            time.sleep(max(need, 0.001))


class AsyncTokenBucket:
    """Async token-bucket rate limiter."""

    def __init__(self, rate_per_sec: float, capacity: int) -> None:
        self.rate = float(rate_per_sec)
        self.capacity = int(capacity)
        self.tokens = float(capacity)
        self.updated_at = time.monotonic()
        self._lock = asyncio.Lock()

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self.updated_at
        if elapsed <= 0:
            return
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        self.updated_at = now

    async def acquire(self, n: float = 1.0) -> None:
        """Wait until n tokens are available and deduct them."""
        while True:
            async with self._lock:
                self._refill()
                if self.tokens >= n:
                    self.tokens -= n
                    return
                need = (n - self.tokens) / self.rate
            await asyncio.sleep(max(need, 0.001))


_SYNC_LIMITERS: Dict[str, SyncTokenBucket] = {}
_ASYNC_LIMITERS: Dict[str, AsyncTokenBucket] = {}
_REGISTRY_LOCK = threading.Lock()


def get_sync_limiter(key: str, rate_per_sec: float, capacity: int) -> SyncTokenBucket:
    with _REGISTRY_LOCK:
        lim = _SYNC_LIMITERS.get(key)
        if lim is None:
            lim = SyncTokenBucket(rate_per_sec, capacity)
            _SYNC_LIMITERS[key] = lim
        return lim


def get_async_limiter(key: str, rate_per_sec: float, capacity: int) -> AsyncTokenBucket:
    with _REGISTRY_LOCK:
        lim = _ASYNC_LIMITERS.get(key)
        if lim is None:
            lim = AsyncTokenBucket(rate_per_sec, capacity)
            _ASYNC_LIMITERS[key] = lim
        return lim


__all__ = [
    "SyncTokenBucket",
    "AsyncTokenBucket",
    "get_sync_limiter",
    "get_async_limiter",
]
