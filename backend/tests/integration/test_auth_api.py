"""Integration tests: auth API."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.integration
@pytest.mark.backend
def test_register_login_me_flow(client: TestClient) -> None:
    r = client.post(
        "/api/v1/auth/register",
        json={
            "username": "alice",
            "email": "alice@example.com",
            "password": "password123",
        },
    )
    assert r.status_code == 201
    body = r.json()
    assert body["username"] == "alice"
    assert "hashed_password" not in body

    login = client.post(
        "/api/v1/auth/login",
        json={"username": "alice", "password": "password123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"


@pytest.mark.integration
@pytest.mark.backend
def test_duplicate_username_conflict(client: TestClient, register_user) -> None:
    register_user(username="bob", email="bob@example.com")
    again = client.post(
        "/api/v1/auth/register",
        json={
            "username": "bob",
            "email": "bob2@example.com",
            "password": "password123",
        },
    )
    assert again.status_code == 409


@pytest.mark.integration
@pytest.mark.backend
def test_login_rejects_bad_password(client: TestClient, register_user) -> None:
    register_user()
    bad = client.post(
        "/api/v1/auth/login",
        json={"username": "tester", "password": "wrong-password"},
    )
    assert bad.status_code == 401


@pytest.mark.integration
@pytest.mark.backend
def test_me_requires_bearer(client: TestClient) -> None:
    assert client.get("/api/v1/auth/me").status_code == 401


@pytest.mark.integration
@pytest.mark.backend
def test_oauth2_form_token(client: TestClient, register_user) -> None:
    register_user(username="formuser", email="form@example.com")
    r = client.post(
        "/api/v1/auth/token",
        data={"username": "formuser", "password": "password123"},
    )
    assert r.status_code == 200
    assert "access_token" in r.json()


@pytest.mark.integration
@pytest.mark.backend
def test_root_index(client: TestClient) -> None:
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["name"] == "SurfacePath"
