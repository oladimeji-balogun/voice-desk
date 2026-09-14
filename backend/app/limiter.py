"""Shared slowapi rate-limiter instance.

A single module-level limiter is mounted on the FastAPI app and injected into
routes that need it.  The limit string comes from ``RATE_LIMIT_SESSION`` in
config (default ``"10/minute"``).  Set it to ``""`` to disable.
"""

from __future__ import annotations

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
