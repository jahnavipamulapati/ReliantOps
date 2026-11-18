from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from reliantops.database.session import get_db
from reliantops.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_database_health_endpoint_success():
    mock_db = MagicMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        response = client.get("/health/database")

        assert response.status_code == 200
        assert response.json() == {
            "status": "healthy",
            "database": "connected",
        }
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_database_health_endpoint_failure():
    mock_db = MagicMock()
    mock_db.execute.side_effect = SQLAlchemyError(
        "Database connection failed"
    )

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        response = client.get("/health/database")

        assert response.status_code == 503
        assert response.json() == {
            "detail": {
                "status": "unhealthy",
                "database": "disconnected",
            }
        }
    finally:
        app.dependency_overrides.pop(get_db, None)
