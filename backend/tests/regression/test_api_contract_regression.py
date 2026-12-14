"""Regression: stable /api/v1 response contracts."""

import pytest
from fastapi.testclient import TestClient


REQUIRED_SCAN_FIELDS = {
    "id",
    "user_id",
    "target",
    "profile",
    "status",
    "progress",
    "error_message",
    "created_at",
    "started_at",
    "completed_at",
}

REQUIRED_USER_FIELDS = {"id", "username", "email", "is_active", "created_at"}


@pytest.mark.regression
@pytest.mark.backend
def test_health_contract(client: TestClient) -> None:
    data = client.get("/api/v1/health").json()
    assert set(data.keys()) >= {"status", "version"}


@pytest.mark.regression
@pytest.mark.backend
def test_user_and_token_contract(client: TestClient, register_user) -> None:
    user = register_user(username="contract", email="contract@example.com")
    assert set(user.keys()) >= REQUIRED_USER_FIELDS
    assert "hashed_password" not in user
    assert "password" not in user

    token = client.post(
        "/api/v1/auth/login",
        json={"username": "contract", "password": "password123"},
    ).json()
    assert set(token.keys()) >= {"access_token", "token_type"}
    assert token["token_type"] == "bearer"


@pytest.mark.regression
@pytest.mark.backend
def test_scan_create_contract(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    scan = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "quick"},
    ).json()
    assert REQUIRED_SCAN_FIELDS.issubset(scan.keys())
    assert scan["status"] == "pending"


@pytest.mark.regression
@pytest.mark.backend
def test_openapi_exposes_v1_paths(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    paths = schema.get("paths", {})
    assert "/api/v1/health" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/scans" in paths
