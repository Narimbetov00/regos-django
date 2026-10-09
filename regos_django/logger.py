"""Logger setup for regos_django."""

from __future__ import annotations

import logging


def setup_logger(name: str = "regos_django") -> logging.Logger:
    """Returns a logger namespaced under regos_django."""
    logger_name = f"regos_django.{name}" if name != "regos_django" else "regos_django"
    return logging.getLogger(logger_name)
