"""
Rate limiting configuration — protects against brute-force and DoS abuse.

Security decisions:
- Default limits applied globally; stricter limits on validation endpoint
- Storage backend configurable (memory for dev, Redis for production clusters)
- Rate-limit exceeded returns HTTP 429 with Retry-After semantics
"""

import os

from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Redis URL enables distributed rate limiting across replicas
_storage_uri = os.environ.get("RATE_LIMIT_STORAGE_URI", "memory://")

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=_storage_uri,
    default_limits=[os.environ.get("RATE_LIMIT_DEFAULT", "200 per minute")],
    headers_enabled=True,
)


def register_limiter(application: Flask) -> Limiter:
    """Attach rate limiter to the Flask application."""
    limiter.init_app(application)
    if application.config.get("TESTING"):
        application.config["RATELIMIT_ENABLED"] = False
    return limiter
