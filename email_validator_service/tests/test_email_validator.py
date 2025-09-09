import pytest
from flask import json


@pytest.fixture
def client():
    """
    Provides a Flask test client for the email_validator_service application.
    """
    from email_validator_service import app

    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.mark.parametrize(
    "payload,expected_valid",
    [
        ({"email": "test@example.com"}, True),
        ({"email": "user.name+tag+sorting@example.co.uk"}, True),
        ({"email": "invalid-email"}, False),
        ({"email": "user@.invalid.com"}, False),
        ({"email": ""}, False),
    ],
)
def test_email_validation(client, payload, expected_valid):
    """
    Ensure that the endpoint correctly validates both valid and invalid email addresses.
    """
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps(payload),
        content_type="application/json",
    )
    assert response.status_code == 200
    data = response.get_json()
    assert "is_valid" in data
    assert data["is_valid"] is expected_valid
    # The original email should be echoed back for convenience
    assert data.get("email") == payload["email"]


def test_missing_email_field_returns_400(client):
    """
    The service should return a 400 Bad Request when the JSON payload does not contain an 'email' key.
    """
    response = client.post(
        "/api/v1/validate_email",
        data=json.dumps({}),
        content_type="application/json",
    )
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data
    assert "email" in data["error"].lower()


def test_invalid_json_returns_400(client):
    """
    The service should return a 400 Bad Request when the request body is not valid JSON.
    """
    response = client.post(
        "/api/v1/validate_email",
        data="this is not json",
        content_type="application/json",
    )
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data
    assert "json" in data["error"].lower()


def test_get_method_not_allowed(client):
    """
    The endpoint only supports POST; a GET request should result in a 405 Method Not Allowed.
    """
    response = client.get("/api/v1/validate_email")
    assert response.status_code == 405
    data = response.get_json()
    assert "error" in data
    assert "method" in data["error"].lower()