from unittest.mock import MagicMock

from sqlalchemy.exc import SQLAlchemyError

from reliantops.database.session import get_db
from reliantops.main import app


def test_create_service(test_client):
    payload = {
        "name": "Payment Service",
        "description": "Handles payment operations",
        "environment": "development",
        "status": "healthy",
    }

    response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Payment Service"
    assert data["description"] == "Handles payment operations"
    assert data["environment"] == "development"
    assert data["status"] == "healthy"
    assert "id" in data
    assert "created_at" in data


def test_list_services(test_client):
    payload = {
        "name": "Monitoring Service",
        "description": "Monitors application health",
        "environment": "testing",
        "status": "healthy",
    }

    create_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert create_response.status_code == 201

    response = test_client.get("/api/v1/services/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Monitoring Service"


def test_get_service(test_client):
    payload = {
        "name": "Inventory Service",
        "description": "Manages inventory",
        "environment": "production",
        "status": "healthy",
    }

    create_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert create_response.status_code == 201
    service_id = create_response.json()["id"]

    response = test_client.get(
        f"/api/v1/services/{service_id}"
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Inventory Service"


def test_update_service(test_client):
    payload = {
        "name": "Order Service",
        "description": "Handles orders",
        "environment": "development",
        "status": "unknown",
    }

    create_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert create_response.status_code == 201
    service_id = create_response.json()["id"]

    updated_payload = {
        "name": "Order Service",
        "description": "Handles order processing",
        "environment": "production",
        "status": "healthy",
    }

    response = test_client.put(
        f"/api/v1/services/{service_id}",
        json=updated_payload,
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Handles order processing"
    assert response.json()["environment"] == "production"
    assert response.json()["status"] == "healthy"


def test_delete_service(test_client):
    payload = {
        "name": "Notification Service",
        "description": "Sends notifications",
        "environment": "testing",
        "status": "healthy",
    }

    create_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert create_response.status_code == 201
    service_id = create_response.json()["id"]

    response = test_client.delete(
        f"/api/v1/services/{service_id}"
    )

    assert response.status_code == 204

    get_response = test_client.get(
        f"/api/v1/services/{service_id}"
    )

    assert get_response.status_code == 404


def test_duplicate_service_name(test_client):
    payload = {
        "name": "Duplicate Service",
        "description": "First service",
        "environment": "testing",
        "status": "healthy",
    }

    first_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert first_response.status_code == 201

    second_response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "A service with this name already exists."
    )


def test_get_nonexistent_service(test_client):
    response = test_client.get("/api/v1/services/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Service not found."


def test_create_service_with_invalid_name(test_client):
    payload = {
        "name": "",
        "description": "Invalid service",
        "environment": "testing",
        "status": "healthy",
    }

    response = test_client.post(
        "/api/v1/services/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_service_database_error(test_client):
    mock_db = MagicMock()

    mock_db.commit.side_effect = SQLAlchemyError(
        "Simulated database failure"
    )

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        payload = {
            "name": "Database Error Service",
            "description": "Testing database failure",
            "environment": "testing",
            "status": "healthy",
        }

        response = test_client.post(
            "/api/v1/services/",
            json=payload,
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "Unable to create service."
        mock_db.rollback.assert_called_once()

    finally:
        app.dependency_overrides.pop(get_db, None)


def test_update_service_database_error(test_client):
    mock_db = MagicMock()
    mock_service = MagicMock()

    mock_db.get.return_value = mock_service
    mock_db.commit.side_effect = SQLAlchemyError(
        "Simulated database failure"
    )

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        payload = {
            "name": "Updated Service",
            "description": "Testing update failure",
            "environment": "testing",
            "status": "healthy",
        }

        response = test_client.put(
            "/api/v1/services/1",
            json=payload,
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "Unable to update service."
        mock_db.rollback.assert_called_once()

    finally:
        app.dependency_overrides.pop(get_db, None)


def test_delete_service_database_error(test_client):
    mock_db = MagicMock()
    mock_service = MagicMock()

    mock_db.get.return_value = mock_service
    mock_db.commit.side_effect = SQLAlchemyError(
        "Simulated database failure"
    )

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        response = test_client.delete(
            "/api/v1/services/1"
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "Unable to delete service."
        mock_db.rollback.assert_called_once()

    finally:
        app.dependency_overrides.pop(get_db, None)


def test_update_nonexistent_service(test_client):
    payload = {
        "name": "Missing Service",
        "description": "Testing missing service update",
        "environment": "testing",
        "status": "healthy",
    }

    response = test_client.put(
        "/api/v1/services/999999",
        json=payload,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Service not found."


def test_delete_nonexistent_service(test_client):
    response = test_client.delete(
        "/api/v1/services/999999"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Service not found."


def test_update_duplicate_service_name(test_client):
    first_payload = {
        "name": "Existing Service",
        "description": "First service",
        "environment": "testing",
        "status": "healthy",
    }

    second_payload = {
        "name": "Another Service",
        "description": "Second service",
        "environment": "testing",
        "status": "healthy",
    }

    first_response = test_client.post(
        "/api/v1/services/",
        json=first_payload,
    )
    second_response = test_client.post(
        "/api/v1/services/",
        json=second_payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    second_service_id = second_response.json()["id"]

    updated_payload = {
        **second_payload,
        "name": "Existing Service",
    }

    response = test_client.put(
        f"/api/v1/services/{second_service_id}",
        json=updated_payload,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A service with this name already exists."
    )
