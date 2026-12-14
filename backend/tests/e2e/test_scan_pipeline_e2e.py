"""End-to-end: register → scan → worker pipeline → graph → PDF."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.models import Scan
from backend.app.workers.scan_worker import process_scan


@pytest.mark.e2e
@pytest.mark.backend
def test_full_authorized_scan_pipeline_e2e(
    client: TestClient,
    auth_header: dict[str, str],
    db_session: Session,
) -> None:
    # Arrange: create job
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "127.0.0.1", "profile": "standard"},
    )
    assert created.status_code == 202
    scan_id = created.json()["id"]

    # Act: worker processes the pending job
    scan = db_session.query(Scan).filter(Scan.id == scan_id).one()
    process_scan(db_session, scan)

    # Assert: completed status + progress
    detail = client.get(f"/api/v1/scans/{scan_id}", headers=auth_header)
    assert detail.status_code == 200
    body = detail.json()
    assert body["status"] == "completed"
    assert body["progress"] == 100
    assert body["error_message"] is None

    assets = client.get(f"/api/v1/scans/{scan_id}/assets", headers=auth_header).json()
    assert len(assets) >= 1
    assert any(len(a.get("services", [])) >= 1 for a in assets)

    findings = client.get(
        f"/api/v1/scans/{scan_id}/findings", headers=auth_header
    ).json()
    assert len(findings) >= 1
    assert all("severity" in f and "confidence" in f for f in findings)

    graph = client.get(f"/api/v1/scans/{scan_id}/graph", headers=auth_header).json()
    assert "nodes" in graph and "edges" in graph and "paths" in graph
    assert "disclaimer" in graph

    report = client.get(f"/api/v1/scans/{scan_id}/report", headers=auth_header)
    assert report.status_code == 200
    assert report.headers["content-type"].startswith("application/pdf")
    assert report.content[:4] == b"%PDF"


@pytest.mark.e2e
@pytest.mark.backend
def test_history_lists_completed_scan(
    client: TestClient,
    auth_header: dict[str, str],
    db_session: Session,
) -> None:
    created = client.post(
        "/api/v1/scans",
        headers=auth_header,
        json={"target": "10.0.0.1", "profile": "quick"},
    )
    scan_id = created.json()["id"]
    process_scan(db_session, db_session.query(Scan).filter(Scan.id == scan_id).one())

    history = client.get("/api/v1/scans", headers=auth_header).json()
    match = next(s for s in history if s["id"] == scan_id)
    assert match["status"] == "completed"
