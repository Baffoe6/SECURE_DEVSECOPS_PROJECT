"""
Secure DevSecOps Pipeline — Flask application entry point.

Security decisions:
- Application factory pattern for testability and explicit configuration
- Secrets and debug mode driven by environment variables (never hard-coded)
- Security headers applied on every response (defense in depth)
- Input validation demonstrated on a dedicated endpoint
- Rate limiting prevents abuse of public endpoints
- Structured JSON logging with request correlation IDs
- Minimal attack surface: only required routes are exposed
"""

import logging
import os
import re
import uuid
from pathlib import Path
from typing import Any

import yaml
from flask import Flask, g, jsonify, request
from werkzeug.exceptions import BadRequest

from app.limiter import limiter, register_limiter
from app.logging_config import configure_logging
from app.metrics import emit_app_info, register_metrics

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration — loaded from environment with secure defaults
# ---------------------------------------------------------------------------

APP_NAME = os.environ.get("APP_NAME", "Secure DevSecOps Pipeline")
APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")
DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
SECRET_KEY = os.environ.get("SECRET_KEY", "")

ALLOWED_HOSTS = {
    h.strip()
    for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if h.strip()
}

_OPENAPI_PATH = Path(__file__).resolve().parent.parent / "docs" / "openapi.yaml"

# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

_EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


def validate_email(email: str) -> str:
    """Validate and normalise an email address."""
    if not email or not isinstance(email, str):
        raise BadRequest("Email address is required.")

    email = email.strip().lower()

    if len(email) > 254:
        raise BadRequest("Email address exceeds maximum length.")

    if not _EMAIL_PATTERN.match(email):
        raise BadRequest("Invalid email address format.")

    return email


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application."""
    configure_logging()
    application = Flask(__name__)

    application.config.update(
        {
            "APP_NAME": APP_NAME,
            "APP_VERSION": APP_VERSION,
            "DEBUG": DEBUG,
            "SECRET_KEY": SECRET_KEY or os.urandom(32).hex(),
            "JSON_SORT_KEYS": False,
            "PROPAGATE_EXCEPTIONS": DEBUG,
            "ALLOWED_HOSTS": ALLOWED_HOSTS,
        }
    )
    if config:
        application.config.update(config)

    register_limiter(application)

    # ------------------------------------------------------------------
    # Request correlation ID for distributed tracing / log aggregation
    # ------------------------------------------------------------------
    @application.before_request
    def assign_request_id() -> None:
        g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    @application.after_request
    def add_request_id_header(response):  # noqa: ANN001
        response.headers["X-Request-ID"] = g.get("request_id", "")
        return response

    # ------------------------------------------------------------------
    # Security headers — applied to every response
    # ------------------------------------------------------------------
    @application.after_request
    def set_security_headers(response):  # noqa: ANN001
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers.pop("Server", None)
        return response

    # ------------------------------------------------------------------
    # Host-header validation
    # ------------------------------------------------------------------
    @application.before_request
    def validate_host() -> None:
        if request.path in ("/health", "/ready", "/metrics"):
            return None

        host = request.host.split(":")[0]
        allowed = application.config.get("ALLOWED_HOSTS", ALLOWED_HOSTS)
        if host not in allowed:
            raise BadRequest("Invalid Host header.")

    # ------------------------------------------------------------------
    # Routes
    # ------------------------------------------------------------------
    @application.route("/", methods=["GET"])
    @limiter.limit("60 per minute")
    def home():
        logger.info("Home endpoint accessed", extra={"request_id": g.get("request_id")})
        return jsonify(
            {
                "application": application.config["APP_NAME"],
                "status": "running",
            }
        )

    @application.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "healthy"})

    @application.route("/ready", methods=["GET"])
    def ready():
        """Readiness probe — confirms app is initialised and can serve traffic."""
        return jsonify({"status": "ready", "version": application.config["APP_VERSION"]})

    @application.route("/version", methods=["GET"])
    def version():
        return jsonify({"version": application.config["APP_VERSION"]})

    @application.route("/validate", methods=["GET"])
    @limiter.limit("30 per minute")
    def validate_input():
        email = request.args.get("email", "")
        validated = validate_email(email)
        return jsonify({"email": validated, "valid": True})

    @application.route("/openapi.json", methods=["GET"])
    def openapi_spec():
        """Serve OpenAPI 3.0 specification."""
        if not _OPENAPI_PATH.exists():
            return jsonify({"error": "OpenAPI specification not found"}), 404
        with _OPENAPI_PATH.open(encoding="utf-8") as spec_file:
            return jsonify(yaml.safe_load(spec_file))

    register_metrics(application)
    emit_app_info(application.config["APP_NAME"], application.config["APP_VERSION"])

    return application


app = create_app()

if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=DEBUG)
