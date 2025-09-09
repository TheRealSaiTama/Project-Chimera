import json
import pytest
from email_validator_service import app


@pytest.fixture
def client():
    app.config.update({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_validate_email_valid(client):
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps({"email": "user@example.com"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data.get("valid") is True


def test_validate_email_invalid(client):
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps({"email": "invalid-email@@example..com"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data.get("valid") is False


def test_validate_email_missing_field(client):
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps({}),
        content_type="application/json",
    )
    # Assuming the service returns 200 with valid false for missing email
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data.get("valid") is False


def test_validate_email_non_json(client):
    response = client.post(
        "/api/v1/validate_email",
        data="email=user@example.com",
        content_type="application/x-www-form-urlencoded",
    )
    # Expect a 400 Bad Request for non‑JSON payload
    assert response.status_code == 400
    # The response may contain an error message; ensure it's JSON if possible
    try:
        data = response.get_json()
        assert isinstance(data, dict)
    except Exception:
        # If not JSON, just ensure the body is not empty
        assert response.data


def test_validate_email_extra_fields(client):
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps({"email": "test@domain.com", "extra": "value"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data.get("valid") is True