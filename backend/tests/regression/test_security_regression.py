"""Regression: security invariants that must not regress."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.regression
@pytest.mark.backend
def test_public_scan_still_blocked(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    r = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "1.1.1.1", "profile": "quick"},
    )
    assert r.status_code == 400


@pytest.mark.regression
@pytest.mark.backend
def test_invalid_token_rejected(client: TestClient) -> None:
    r = client.get(
        "/api/v1/scans",
        headers={"Authorization": "Bearer not-a-real-token"},
    )
    assert r.status_code == 401


@pytest.mark.regression
@pytest.mark.backend
def test_missing_auth_on_report(client: TestClient) -> None:
    assert client.get("/api/v1/scans/1/report").status_code == 401


@pytest.mark.regression
@pytest.mark.backend
def test_profile_enum_only(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    for bad in ["aggressive", "custom", ""]:
        r = client.post(
            "/api/v1/scans",
            headers=auth_header,
            json={"target": "127.0.0.1", "profile": bad},
        )
        assert r.status_code == 422, bad
