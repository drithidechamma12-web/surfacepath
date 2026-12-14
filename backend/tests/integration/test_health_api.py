"""Integration tests: health endpoint."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.integration
@pytest.mark.backend
def test_health_ok(client: TestClient) -> None:
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "version" in data
