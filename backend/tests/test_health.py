from fastapi.testclient import TestClient

from app.api.v1.endpoints import health as health_endpoint
from app.main import app


def test_health_endpoint_without_database_configured(monkeypatch):
    """The API should be testable before PostgreSQL is configured."""
    monkeypatch.setattr(health_endpoint.settings, "database_url", None)
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "api"
    assert payload["database"] == "not_configured"


def test_health_endpoint_with_database_connection(monkeypatch):
    """Exercise the DB-connected branch without requiring a real DB in unit tests."""
    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def execute(self, statement):
            assert str(statement) == "SELECT 1"
            return 1

    class FakeEngine:
        def connect(self):
            return FakeConnection()

    monkeypatch.setattr(health_endpoint.settings, "database_url", "postgresql+psycopg://test")
    monkeypatch.setattr(health_endpoint, "get_engine", lambda: FakeEngine())
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["database"] == "connected"
