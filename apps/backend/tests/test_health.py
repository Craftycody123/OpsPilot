
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db


client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "opspilot-api",
    }


def test_database_health():
    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/v1/health/db")

        assert response.status_code == 200
        assert response.json() == {
            "status": "healthy",
            "database": "connected",
        }

        mock_db.execute.assert_called_once()

    finally:
        app.dependency_overrides.clear()


def test_database_health_failure():
    mock_db = MagicMock()

    mock_db.execute.side_effect = Exception(
        "Database unavailable"
    )

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/v1/health/db")

        assert response.status_code == 503
        assert response.json() == {
            "detail": "Database connection failed"
        }

    finally:
        app.dependency_overrides.clear()
