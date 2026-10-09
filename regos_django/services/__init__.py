"""Services package for regos_django."""

from __future__ import annotations

from regos_django.services.service import RegosAPIService
from regos_django.services.batch import BatchService
from regos_django.services.registry import attach_generated_services

__all__ = [
    "RegosAPIService",
    "BatchService",
    "attach_generated_services",
]
