"""Integration tests: cross-user authorization."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.models import Scan
from backend.app.workers.scan_worker import process_scan


@pytest.mark.integration
@pytest.mark.backend
def test_user_cannot_read_another_users_scan(
    client: TestClient,
    auth_header: dict[str, str],
    second_auth_header: dict[str, str],
) -> None:
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "quick"},
    )
    scan_id = created.json()["id"]

    denied = client.get(f"/api/v1/scans/{scan_id}", headers=second_auth_header)
    assert denied.status_code == 403

    denied_assets = client.get(
        f"/api/v1/scans/{scan_id}/assets", headers=second_auth_header
    )
    assert denied_assets.status_code == 403


@pytest.mark.integration
@pytest.mark.backend
def test_user_cannot_download_another_users_report(
    client: TestClient,
    auth_header: dict[str, str],
    second_auth_header: dict[str, str],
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

    denied = client.get(
        f"/api/v1/scans/{scan_id}/report", headers=second_auth_header
    )
    assert denied.status_code == 403
