"""Shared fixtures for SurfacePath test suites."""

from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Force safe test defaults before app/settings import side effects.
os.environ["MOCK_NMAP"] = "true"
os.environ["SCAN_ALLOW_PRIVATE_ONLY"] = "true"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["NVD_API_KEY"] = ""

from backend.app.core.config import get_settings
from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import create_app

get_settings.cache_clear()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    app = create_app()

    def _override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def register_user(client: TestClient):
    def _register(
        username: str = "tester",
        email: str = "tester@example.com",
        password: str = "password123",
    ) -> dict:
        resp = client.post(
            "/api/v1/auth/register",
            json={"username": username, "email": email, "password": password},
        )
        assert resp.status_code == 201, resp.text
        return resp.json()

    return _register


@pytest.fixture()
def auth_header(client: TestClient, register_user) -> dict[str, str]:
    register_user()
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "tester", "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def second_auth_header(client: TestClient, register_user) -> dict[str, str]:
    register_user(
        username="other",
        email="other@example.com",
        password="password123",
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "other", "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}
