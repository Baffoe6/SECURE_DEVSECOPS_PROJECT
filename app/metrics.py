"""
Prometheus metrics for the Secure DevSecOps Pipeline application.

Security decisions:
- Metrics endpoint exposes operational data only (no PII)
- /metrics is excluded from Host-header validation for K8s/Prometheus scrapers
- Standard prometheus_client library avoids custom metric parsing vulnerabilities
"""

import time

from flask import Response, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# ---------------------------------------------------------------------------
# Metric definitions
# ---------------------------------------------------------------------------

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests received",
    ["method", "endpoint", "status"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

APP_INFO = Counter(
    "app_info_total",
    "Application metadata (incremented once at startup)",
    ["name", "version"],
)


def register_metrics(application) -> None:  # noqa: ANN001
    """Register Prometheus middleware and the /metrics route on the Flask app."""

    @application.before_request
    def start_request_timer() -> None:
        request.start_time = time.perf_counter()  # type: ignore[attr-defined]

    @application.after_request
    def record_request_metrics(response):  # noqa: ANN001
        if hasattr(request, "start_time"):
            elapsed = time.perf_counter() - request.start_time  # type: ignore[attr-defined]
            endpoint = request.endpoint or "unknown"
            HTTP_REQUEST_DURATION_SECONDS.labels(
                method=request.method, endpoint=endpoint
            ).observe(elapsed)

        endpoint = request.endpoint or "unknown"
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code),
        ).inc()
        return response

    @application.route("/metrics", methods=["GET"])
    def metrics():
        """Prometheus scrape endpoint — excluded from Host-header validation."""
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


def emit_app_info(name: str, version: str) -> None:
    """Emit application info metric once at startup."""
    APP_INFO.labels(name=name, version=version).inc()
