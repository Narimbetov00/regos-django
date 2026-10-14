"""Asynchronous HTTP transport for REGOS API."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional, Type, TypeVar
import httpx
from pydantic import BaseModel

from regos_django.exceptions import (
    RegosAuthError,
    RegosNetworkError,
    RegosRateLimitError,
)
from regos_django.logger import setup_logger
from regos_django.transport.base import BaseTransportHelper
from regos_django.transport.rate_limiter import get_async_limiter

logger = setup_logger("async_transport")
TResponse = TypeVar("TResponse", bound=BaseModel)


class AsyncTransport:
    """Asynchronous HTTP transport using httpx.AsyncClient."""

    def __init__(
        self,
        base_url: str,
        integration_id: str,
        bearer_token: Optional[str] = None,
        timeout: int = 60,
        rate_limit_rps: int = 2,
        rate_limit_burst: int = 30,
        max_retries: int = 3,
        auto_raise_for_errors: bool = True,
        verify_ssl: bool = True,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.integration_id = integration_id
        self.bearer_token = bearer_token
        self.timeout = timeout
        self.max_retries = max_retries
        self.auto_raise = auto_raise_for_errors
        self.verify_ssl = verify_ssl
        self._limiter = get_async_limiter(self.integration_id, rate_limit_rps, rate_limit_burst)
        self._client: Optional[httpx.AsyncClient] = None
        self._client_loop: Any = None

    @property
    def client(self) -> httpx.AsyncClient:
        try:
            current_loop = asyncio.get_running_loop()
        except RuntimeError:
            current_loop = None

        if (
            self._client is None
            or self._client.is_closed
            or (self._client_loop is not None and self._client_loop != current_loop)
        ):
            self._client = httpx.AsyncClient(timeout=self.timeout, verify=self.verify_ssl)
            self._client_loop = current_loop
        return self._client

    async def aclose(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def __aenter__(self) -> "AsyncTransport":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.aclose()

    async def post(
        self,
        method_path: str,
        data: Any = None,
        response_model: Optional[Type[TResponse]] = None,
    ) -> Any:
        url = BaseTransportHelper.build_url(self.base_url, self.integration_id, method_path)
        trace_id = BaseTransportHelper.new_trace_id()
        payload = BaseTransportHelper.serialize_payload(data) if data is not None else {}
        headers = BaseTransportHelper.build_headers(trace_id, self.bearer_token, with_json=True)

        logger.debug("[trace:%s] POST %s (async)", trace_id, url)

        last_response: Optional[httpx.Response] = None
        for attempt in range(self.max_retries):
            await self._limiter.acquire()
            try:
                resp = await self.client.post(url, json=payload, headers=headers)
                last_response = resp
            except (httpx.TimeoutException, httpx.NetworkError) as err:
                if attempt >= self.max_retries - 1:
                    raise RegosNetworkError(f"Network error calling {url}: {err}") from err
                await asyncio.sleep(1.0 * (2 ** attempt))
                continue

            if resp.status_code == 429:
                delay = BaseTransportHelper.calculate_rate_limit_delay(
                    resp.headers.get("Retry-After"),
                    attempt,
                )
                logger.warning(
                    "[trace:%s] 429 Rate limited on %s, backing off for %.2fs (attempt %d/%d)",
                    trace_id,
                    url,
                    delay,
                    attempt + 1,
                    self.max_retries,
                )
                if attempt >= self.max_retries - 1:
                    raise RegosRateLimitError(
                        f"Rate limit exceeded for {url}",
                        retry_after=delay,
                    )
                await asyncio.sleep(delay)
                continue

            if resp.status_code == 401:
                raise RegosAuthError(f"401 Unauthorized for {url}: check integration key or bearer token.")

            if resp.status_code >= 500 and attempt < self.max_retries - 1:
                await asyncio.sleep(1.0 * (2 ** attempt))
                continue

            # Process body
            return BaseTransportHelper.handle_response_content(
                raw_bytes=resp.content,
                status_code=resp.status_code,
                response_model=response_model,
                auto_raise=self.auto_raise,
            )

        if last_response is not None:
            return BaseTransportHelper.handle_response_content(
                raw_bytes=last_response.content,
                status_code=last_response.status_code,
                response_model=response_model,
                auto_raise=self.auto_raise,
            )

        raise RegosNetworkError(f"Failed to execute request to {url}")

    async def post_multipart(
        self,
        method_path: str,
        data: Dict[str, Any],
        files: Dict[str, Any],
        response_model: Optional[Type[TResponse]] = None,
    ) -> Any:
        url = BaseTransportHelper.build_url(self.base_url, self.integration_id, method_path)
        trace_id = BaseTransportHelper.new_trace_id()
        headers = BaseTransportHelper.build_headers(trace_id, self.bearer_token, with_json=False)

        await self._limiter.acquire()
        try:
            resp = await self.client.post(url, data=data, files=files, headers=headers)
        except (httpx.TimeoutException, httpx.NetworkError) as err:
            raise RegosNetworkError(f"Multipart upload failed for {url}: {err}") from err

        if resp.status_code == 401:
            raise RegosAuthError(f"401 Unauthorized for {url}")

        return BaseTransportHelper.handle_response_content(
            raw_bytes=resp.content,
            status_code=resp.status_code,
            response_model=response_model,
            auto_raise=self.auto_raise,
        )


__all__ = ["AsyncTransport"]
