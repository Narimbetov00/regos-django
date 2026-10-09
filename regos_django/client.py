"""REGOS Client facades (Sync & Async) for Django."""

from __future__ import annotations

import inspect
from types import SimpleNamespace
from typing import Any, Dict, Optional, Type, TypeVar
from asgiref.sync import async_to_sync
from pydantic import BaseModel

from regos_django.conf import regos_settings
from regos_django.exceptions import RegosConfigurationError
from regos_django.logger import setup_logger
from regos_django.services.batch import BatchService
from regos_django.services.registry import attach_generated_services
from regos_django.transport.async_transport import AsyncTransport
from regos_django.transport.sync_transport import SyncTransport

logger = setup_logger("client")
T = TypeVar("T")


class SyncServiceProxy:
    """Wraps an async service so its coroutine methods run synchronously."""

    def __init__(self, service: Any) -> None:
        self._service = service

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._service, name)
        if inspect.iscoroutinefunction(attr):
            return async_to_sync(attr)
        return attr

    def __dir__(self) -> list[str]:
        return dir(self._service)


class SyncNamespaceProxy:
    """Wraps a namespace (e.g. references, docs) to proxy underlying services."""

    def __init__(self, namespace: Any) -> None:
        self._namespace = namespace

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._namespace, name)
        if isinstance(attr, SimpleNamespace):
            return SyncNamespaceProxy(attr)
        return SyncServiceProxy(attr)

    def __dir__(self) -> list[str]:
        return dir(self._namespace)


class AsyncRegosClient:
    """
    Asynchronous REGOS client facade.
    
    Provides typed access to all domain services:
        await client.references.item.get(...)
        await client.docs.doc_order_delivery.add_full(...)
        await client.batch.run(...)
    """

    def __init__(
        self,
        connected_integration_id: Optional[str] = None,
        base_url: Optional[str] = None,
        bearer_token: Optional[str] = None,
        timeout: Optional[int] = None,
        rate_limit_rps: Optional[int] = None,
        rate_limit_burst: Optional[int] = None,
        max_retries: Optional[int] = None,
        auto_raise_for_errors: Optional[bool] = None,
        verify_ssl: Optional[bool] = None,
    ) -> None:
        if connected_integration_id is not None:
            self.connected_integration_id = str(connected_integration_id).strip()
        else:
            self.connected_integration_id = str(regos_settings.connected_integration_id or "").strip()

        if not self.connected_integration_id:
            raise RegosConfigurationError(
                "connected_integration_id must be provided or configured in Django settings.REGOS."
            )

        self.base_url = str(base_url or regos_settings.base_url).rstrip("/")
        self.bearer_token = bearer_token or regos_settings.bearer_token
        self.timeout = timeout if timeout is not None else regos_settings.timeout
        self.rate_limit_rps = (
            rate_limit_rps if rate_limit_rps is not None else regos_settings.rate_limit_rps
        )
        self.rate_limit_burst = (
            rate_limit_burst if rate_limit_burst is not None else regos_settings.rate_limit_burst
        )
        self.max_retries = max_retries if max_retries is not None else regos_settings.max_retries
        self.auto_raise = (
            auto_raise_for_errors
            if auto_raise_for_errors is not None
            else regos_settings.auto_raise_for_errors
        )
        self.verify_ssl = verify_ssl if verify_ssl is not None else regos_settings.verify_ssl

        self.transport = AsyncTransport(
            base_url=self.base_url,
            integration_id=self.connected_integration_id,
            bearer_token=self.bearer_token,
            timeout=self.timeout,
            rate_limit_rps=self.rate_limit_rps,
            rate_limit_burst=self.rate_limit_burst,
            max_retries=self.max_retries,
            auto_raise_for_errors=self.auto_raise,
            verify_ssl=self.verify_ssl,
        )

        # Namespaces & batch service
        self.batch = BatchService(self)
        attach_generated_services(self)

    async def aclose(self) -> None:
        """Closes the underlying HTTP transport."""
        await self.transport.aclose()

    async def __aenter__(self) -> "AsyncRegosClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.aclose()

    async def call(
        self,
        path: str,
        body: Any = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Direct async call to any REGOS method."""
        return await self.transport.post(path, data=body, response_model=response_model)

    async def call_multipart(
        self,
        path: str,
        data: Dict[str, Any],
        files: Dict[str, Any],
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Direct async multipart/form-data upload to REGOS."""
        return await self.transport.post_multipart(
            path, data=data, files=files, response_model=response_model
        )

    async def ping(self) -> dict[str, Any]:
        """Checks connection to REGOS."""
        try:
            return await self.call("Sys/CurrentTimeStamp")
        except Exception:
            return await self.call("Account/Get")


class RegosClient:
    """
    Synchronous REGOS client facade (Recommended for standard Django views & Celery).
    
    Provides typed, synchronous access to all domain services:
        client.references.item.get(...)
        client.docs.doc_order_delivery.add_full(...)
        client.batch.run(...)
    """

    def __init__(
        self,
        connected_integration_id: Optional[str] = None,
        base_url: Optional[str] = None,
        bearer_token: Optional[str] = None,
        timeout: Optional[int] = None,
        rate_limit_rps: Optional[int] = None,
        rate_limit_burst: Optional[int] = None,
        max_retries: Optional[int] = None,
        auto_raise_for_errors: Optional[bool] = None,
        verify_ssl: Optional[bool] = None,
    ) -> None:
        if connected_integration_id is not None:
            self.connected_integration_id = str(connected_integration_id).strip()
        else:
            self.connected_integration_id = str(regos_settings.connected_integration_id or "").strip()

        if not self.connected_integration_id:
            raise RegosConfigurationError(
                "connected_integration_id must be provided or configured in Django settings.REGOS."
            )

        self.base_url = str(base_url or regos_settings.base_url).rstrip("/")
        self.bearer_token = bearer_token or regos_settings.bearer_token
        self.timeout = timeout if timeout is not None else regos_settings.timeout
        self.rate_limit_rps = (
            rate_limit_rps if rate_limit_rps is not None else regos_settings.rate_limit_rps
        )
        self.rate_limit_burst = (
            rate_limit_burst if rate_limit_burst is not None else regos_settings.rate_limit_burst
        )
        self.max_retries = max_retries if max_retries is not None else regos_settings.max_retries
        self.auto_raise = (
            auto_raise_for_errors
            if auto_raise_for_errors is not None
            else regos_settings.auto_raise_for_errors
        )
        self.verify_ssl = verify_ssl if verify_ssl is not None else regos_settings.verify_ssl

        # Underlying async client for service attachment
        self._async_client = AsyncRegosClient(
            connected_integration_id=self.connected_integration_id,
            base_url=self.base_url,
            bearer_token=self.bearer_token,
            timeout=self.timeout,
            rate_limit_rps=self.rate_limit_rps,
            rate_limit_burst=self.rate_limit_burst,
            max_retries=self.max_retries,
            auto_raise_for_errors=self.auto_raise,
            verify_ssl=self.verify_ssl,
        )

        # Proxied synchronous services & namespaces
        self.batch = SyncServiceProxy(self._async_client.batch)
        self.references = SyncNamespaceProxy(self._async_client.references)
        self.docs = SyncNamespaceProxy(self._async_client.docs)
        self.crm = SyncNamespaceProxy(self._async_client.crm)
        self.rbac = SyncNamespaceProxy(self._async_client.rbac)
        self.reports = SyncNamespaceProxy(self._async_client.reports)
        self.webhooks = SyncNamespaceProxy(self._async_client.webhooks)
        self.widgets = SyncNamespaceProxy(self._async_client.widgets)
        self.common = SyncNamespaceProxy(self._async_client.common)

    def close(self) -> None:
        """Closes the underlying transport."""
        async_to_sync(self._async_client.aclose)()

    def __enter__(self) -> "RegosClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def call(
        self,
        path: str,
        body: Any = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Direct synchronous call to any REGOS method."""
        return async_to_sync(self._async_client.call)(
            path=path, body=body, response_model=response_model
        )

    def call_multipart(
        self,
        path: str,
        data: Dict[str, Any],
        files: Dict[str, Any],
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Direct synchronous multipart upload to REGOS."""
        return async_to_sync(self._async_client.call_multipart)(
            path=path, data=data, files=files, response_model=response_model
        )

    def ping(self) -> dict[str, Any]:
        """Checks connection to REGOS synchronously."""
        return async_to_sync(self._async_client.ping)()

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._async_client, name)
        if isinstance(attr, SimpleNamespace):
            return SyncNamespaceProxy(attr)
        if hasattr(attr, "_call") or hasattr(attr, "REQUEST_MODELS"):
            return SyncServiceProxy(attr)
        return attr

    def __dir__(self) -> list[str]:
        base_attrs = set(super().__dir__())
        async_attrs = set(dir(self._async_client))
        return sorted(base_attrs | async_attrs)


class _LazyRegosClientProxy:
    """Lazy proxy so `from regos_django import regos_client` works before settings load."""

    _instance: Optional[RegosClient] = None

    def _get_client(self) -> RegosClient:
        if self._instance is None:
            self._instance = RegosClient()
        return self._instance

    def __getattr__(self, name: str) -> Any:
        return getattr(self._get_client(), name)

    def __dir__(self) -> list[str]:
        return dir(self._get_client())


regos_client: RegosClient = _LazyRegosClientProxy()  # type: ignore[assignment]


def get_regos_client(connected_integration_id: Optional[str] = None, **kwargs: Any) -> RegosClient:
    """Factory function for creating a synchronous RegosClient."""
    return RegosClient(connected_integration_id=connected_integration_id, **kwargs)


def get_async_regos_client(
    connected_integration_id: Optional[str] = None, **kwargs: Any
) -> AsyncRegosClient:
    """Factory function for creating an asynchronous AsyncRegosClient."""
    return AsyncRegosClient(connected_integration_id=connected_integration_id, **kwargs)


__all__ = [
    "RegosClient",
    "AsyncRegosClient",
    "regos_client",
    "get_regos_client",
    "get_async_regos_client",
    "SyncServiceProxy",
    "SyncNamespaceProxy",
]
