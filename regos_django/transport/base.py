"""Base transport utilities and constants for REGOS clients."""

from __future__ import annotations

import email.utils
import gzip
import json
import random
import time
import uuid
from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel

from regos_django.exceptions import (
    RegosAPIError,
    RegosAuthError,
    RegosNetworkError,
    RegosRateLimitError,
)
from regos_django.logger import setup_logger

logger = setup_logger("transport")
T = TypeVar("T")


class BaseTransportHelper:
    """Helper methods shared between sync and async transports."""

    @staticmethod
    def build_url(base_url: str, integration_id: str, method_path: str) -> str:
        clean_base = str(base_url).rstrip("/")
        clean_method = str(method_path).lstrip("/")
        return f"{clean_base}/gateway/out/{integration_id}/v1/{clean_method}"

    @staticmethod
    def new_trace_id() -> str:
        return uuid.uuid4().hex[:12]

    @staticmethod
    def serialize_payload(data: Any) -> Any:
        if isinstance(data, BaseModel):
            return data.model_dump(mode="json", exclude_none=True, by_alias=True)
        if data is None or isinstance(data, (str, int, float, bool)):
            return data
        if isinstance(data, list):
            return [BaseTransportHelper.serialize_payload(item) for item in data]
        if isinstance(data, dict):
            return {
                key: BaseTransportHelper.serialize_payload(value)
                for key, value in data.items()
            }
        raise TypeError(f"Unsupported payload type for REGOS request: {type(data)}")

    @staticmethod
    def build_headers(
        trace_id: str,
        bearer_token: Optional[str] = None,
        with_json: bool = True,
    ) -> Dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Request-Id": trace_id,
        }
        if with_json:
            headers["Content-Type"] = "application/json;charset=utf-8"
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        return headers

    @staticmethod
    def decompress_if_gzip(raw: bytes) -> tuple[bytes, bool]:
        if raw.startswith(b"\x1f\x8b"):
            try:
                return gzip.decompress(raw), True
            except Exception:
                return raw, True
        return raw, False

    @staticmethod
    def parse_retry_after(value: Optional[str]) -> Optional[float]:
        text = str(value or "").strip()
        if not text:
            return None
        try:
            return max(float(text), 0.0)
        except ValueError:
            pass
        try:
            dt = email.utils.parsedate_to_datetime(text)
            return max(dt.timestamp() - time.time(), 0.0)
        except Exception:
            return None

    @staticmethod
    def calculate_rate_limit_delay(
        retry_after_header: Optional[str],
        attempt: int,
        base_delay: float = 1.0,
        max_delay: float = 30.0,
    ) -> float:
        parsed = BaseTransportHelper.parse_retry_after(retry_after_header)
        if parsed is not None:
            return min(max(parsed, 0.1), max_delay)
        exp = base_delay * (2 ** max(attempt, 0))
        jitter = random.uniform(0, min(exp * 0.25, 1.0))
        return min(exp + jitter, max_delay)

    @staticmethod
    def handle_response_content(
        raw_bytes: bytes,
        status_code: int,
        response_model: Optional[Type[T]] = None,
        auto_raise: bool = True,
    ) -> Any:
        dec_bytes, _ = BaseTransportHelper.decompress_if_gzip(raw_bytes)
        text = dec_bytes.decode("utf-8", errors="replace")

        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as err:
            if status_code >= 400:
                raise RegosNetworkError(f"HTTP {status_code} Error: {text}") from err
            raise RegosNetworkError(f"Invalid JSON returned by REGOS: {text}") from err

        if isinstance(parsed, dict):
            # Check for business error inside response
            if parsed.get("ok") is False and auto_raise:
                err_code = int(parsed.get("error", 0))
                description = str(parsed.get("description", "Unknown REGOS error"))
                raise RegosAPIError(code=err_code, description=description, raw_response=parsed)

        if response_model is not None:
            if hasattr(response_model, "model_validate"):
                return response_model.model_validate(parsed)
            if hasattr(response_model, "parse_obj"):
                return response_model.parse_obj(parsed)
            return response_model(**parsed)

        return parsed


__all__ = ["BaseTransportHelper"]
