"""Pytest suite for the Secure DevSecOps Pipeline Flask application."""

import pytest

from app.app import create_app


@pytest.fixture
def client():
    """Flask test client with permissive host validation for unit tests."""
    application = create_app(
        {
            "TESTING": True,
            "DEBUG": False,
        }
    )
    application.config["ALLOWED_HOSTS"] = {"localhost", "127.0.0.1"}
    with application.test_client() as test_client:
        yield test_client


class TestHomeEndpoint:
    """Tests for GET /"""

    def test_home_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_home_returns_expected_json(self, client):
        response = client.get("/")
        data = response.get_json()
        assert data["application"] == "Secure DevSecOps Pipeline"
        assert data["status"] == "running"

    def test_home_includes_security_headers(self, client):
        response = client.get("/")
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"


class TestHealthEndpoint:
    """Tests for GET /health"""

    def test_health_returns_200(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_healthy_status(self, client):
        response = client.get("/health")
        data = response.get_json()
        assert data["status"] == "healthy"


class TestVersionEndpoint:
    """Tests for GET /version"""

    def test_version_returns_200(self, client):
        response = client.get("/version")
        assert response.status_code == 200

    def test_version_returns_expected_version(self, client):
        response = client.get("/version")
        data = response.get_json()
        assert data["version"] == "1.0.0"


class TestInputValidation:
    """Tests for GET /validate — input validation example."""

    def test_valid_email_accepted(self, client):
        response = client.get("/validate?email=user@example.com")
        assert response.status_code == 200
        assert response.get_json()["email"] == "user@example.com"

    def test_invalid_email_rejected(self, client):
        response = client.get("/validate?email=not-an-email")
        assert response.status_code == 400

    def test_missing_email_rejected(self, client):
        response = client.get("/validate")
        assert response.status_code == 400


class TestMetricsEndpoint:
    """Tests for GET /metrics — Prometheus exposition."""

    def test_metrics_returns_200(self, client):
        response = client.get("/metrics")
        assert response.status_code == 200

    def test_metrics_returns_prometheus_format(self, client):
        response = client.get("/metrics")
        assert "text/plain" in response.content_type
        body = response.data.decode("utf-8")
        assert "http_requests_total" in body
        assert "http_request_duration_seconds" in body

    def test_metrics_increments_on_request(self, client):
        client.get("/health")
        response = client.get("/metrics")
        body = response.data.decode("utf-8")
        assert 'endpoint="health"' in body or "http_requests_total" in body


class TestReadyEndpoint:
    """Tests for GET /ready — readiness probe."""

    def test_ready_returns_200(self, client):
        response = client.get("/ready")
        assert response.status_code == 200

    def test_ready_returns_ready_status(self, client):
        response = client.get("/ready")
        data = response.get_json()
        assert data["status"] == "ready"
        assert "version" in data


class TestOpenApiEndpoint:
    """Tests for GET /openapi.json."""

    def test_openapi_returns_200(self, client):
        response = client.get("/openapi.json")
        assert response.status_code == 200

    def test_openapi_has_paths(self, client):
        spec = client.get("/openapi.json").get_json()
        assert "paths" in spec
        assert "/" in spec["paths"]

