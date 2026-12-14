"""Integration tests: scan create/list/get/cancel."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.models import Scan
from backend.app.workers.scan_worker import process_scan


@pytest.mark.integration
@pytest.mark.backend
def test_create_list_get_scan(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "quick"},
    )
    assert created.status_code == 202
    scan = created.json()
    assert scan["status"] == "pending"
    assert scan["profile"] == "quick"

    listed = client.get("/api/v1/scans", headers=auth_header)
    assert listed.status_code == 200
    assert any(s["id"] == scan["id"] for s in listed.json())

    detail = client.get(f"/api/v1/scans/{scan['id']}", headers=auth_header)
    assert detail.status_code == 200
    assert detail.json()["target"] == "127.0.0.1"


@pytest.mark.integration
@pytest.mark.backend
def test_reject_public_target(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    r = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "8.8.8.8", "profile": "quick"},
    )
    assert r.status_code == 400


@pytest.mark.integration
@pytest.mark.backend
def test_reject_raw_nmap_profile_injection(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    r = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "-sV; rm -rf /"},
    )
    assert r.status_code == 422


@pytest.mark.integration
@pytest.mark.backend
def test_cancel_pending_scan(
    client: TestClient, auth_header: dict[str, str]
) -> None:
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "quick"},
    )
    scan_id = created.json()["id"]
    cancelled = client.post(
        f"/api/v1/scans/{scan_id}/cancel", headers=auth_header
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


@pytest.mark.integration
@pytest.mark.backend
def test_scans_require_auth(client: TestClient) -> None:
    assert client.get("/api/v1/scans").status_code == 401
    assert (
        client.post(
            "/api/v1/scans", json={"target": "127.0.0.1", "profile": "quick"}
        ).status_code
        == 401
    )


@pytest.mark.integration
@pytest.mark.backend
def test_asset_and_finding_detail_after_pipeline(
    client: TestClient,
    auth_header: dict[str, str],
    db_session: Session,
) -> None:
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "quick"},
    )
    scan_id = created.json()["id"]
    scan = db_session.query(Scan).filter(Scan.id == scan_id).one()
    process_scan(db_session, scan)

    assets = client.get(f"/api/v1/scans/{scan_id}/assets", headers=auth_header)
    assert assets.status_code == 200
    asset_id = assets.json()[0]["id"]
    asset = client.get(f"/api/v1/assets/{asset_id}", headers=auth_header)
    assert asset.status_code == 200

    findings = client.get(f"/api/v1/scans/{scan_id}/findings", headers=auth_header)
    assert findings.status_code == 200
    assert len(findings.json()) >= 1
    finding_id = findings.json()[0]["id"]
    finding = client.get(f"/api/v1/findings/{finding_id}", headers=auth_header)
    assert finding.status_code == 200
