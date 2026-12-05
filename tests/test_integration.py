"""Integration tests — end-to-end API flow validation."""

import pytest

from app.app import create_app


@pytest.fixture
def client():
    application = create_app({"TESTING": True, "DEBUG": False})
    application.config["ALLOWED_HOSTS"] = {"localhost", "127.0.0.1"}
    with application.test_client() as test_client:
        yield test_client


class TestApiFlow:
    """Full API workflow integration tests."""

    def test_health_ready_version_chain(self, client):
        health = client.get("/health")
        assert health.status_code == 200
        assert health.get_json()["status"] == "healthy"

        ready = client.get("/ready")
        assert ready.status_code == 200
        assert ready.get_json()["status"] == "ready"

        version = client.get("/version")
        assert version.status_code == 200
        assert "version" in version.get_json()

    def test_openapi_spec_available(self, client):
        response = client.get("/openapi.json")
        assert response.status_code == 200
        spec = response.get_json()
        assert spec["openapi"] == "3.0.3"
        assert "/health" in spec["paths"]

    def test_request_id_header_present(self, client):
        response = client.get("/health")
        assert "X-Request-ID" in response.headers
        assert len(response.headers["X-Request-ID"]) > 0

    def test_custom_request_id_propagated(self, client):
        response = client.get("/health", headers={"X-Request-ID": "test-correlation-id"})
        assert response.headers["X-Request-ID"] == "test-correlation-id"

    def test_security_headers_on_all_endpoints(self, client):
        for path in ["/", "/health", "/ready", "/version"]:
            response = client.get(path)
            assert response.headers.get("X-Content-Type-Options") == "nosniff"
            assert response.headers.get("X-Frame-Options") == "DENY"

    def test_invalid_host_rejected(self, client):
        response = client.get("/", headers={"Host": "evil.example.com"})
        assert response.status_code == 400

    def test_metrics_excludes_from_host_validation(self, client):
        response = client.get("/metrics", headers={"Host": "prometheus.internal"})
        assert response.status_code == 200
