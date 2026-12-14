from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models import Asset, Finding, Scan, User
from backend.app.schemas.asset import AssetOut
from backend.app.schemas.finding import FindingOut
from backend.app.schemas.graph import GraphOut
from backend.app.schemas.scan import ScanCreate, ScanOut
from backend.app.services.graph_analyzer import graph_from_json
from backend.app.services.pdf_report import generate_scan_report
from backend.app.services.target_validator import validate_target
from backend.app.core.exceptions import AppError

router = APIRouter(prefix="/scans", tags=["scans"])


def _owned_scan(db: Session, scan_id: int, user: User) -> Scan:
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not allowed to access this scan")
    return scan


@router.post("", response_model=ScanOut, status_code=status.HTTP_202_ACCEPTED)
def create_scan(
    payload: ScanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Scan:
    try:
        target = validate_target(payload.target)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    scan = Scan(
        user_id=current_user.id,
        target=target,
        profile=payload.profile,
        status="pending",
        progress=0,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan


@router.get("", response_model=list[ScanOut])
def list_scans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Scan]:
    return (
        db.query(Scan)
        .filter(Scan.user_id == current_user.id)
        .order_by(Scan.created_at.desc())
        .all()
    )


@router.get("/{scan_id}", response_model=ScanOut)
def get_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Scan:
    return _owned_scan(db, scan_id, current_user)


@router.post("/{scan_id}/cancel", response_model=ScanOut)
def cancel_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Scan:
    scan = _owned_scan(db, scan_id, current_user)
    if scan.status not in {"pending", "running"}:
        raise HTTPException(status_code=409, detail="Scan cannot be cancelled")
    scan.status = "cancelled"
    scan.completed_at = datetime.now(timezone.utc)
    scan.error_message = "Cancelled by user"
    db.commit()
    db.refresh(scan)
    return scan


@router.get("/{scan_id}/assets", response_model=list[AssetOut])
def list_assets(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Asset]:
    _owned_scan(db, scan_id, current_user)
    return db.query(Asset).filter(Asset.scan_id == scan_id).all()


@router.get("/{scan_id}/findings", response_model=list[FindingOut])
def list_findings(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Finding]:
    _owned_scan(db, scan_id, current_user)
    return (
        db.query(Finding)
        .join(Asset)
        .filter(Asset.scan_id == scan_id)
        .order_by(Finding.id.asc())
        .all()
    )


@router.get("/{scan_id}/graph", response_model=GraphOut)
def get_graph(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> GraphOut:
    scan = _owned_scan(db, scan_id, current_user)
    if not scan.graph_json:
        return GraphOut(nodes=[], edges=[], paths=[])
    return graph_from_json(scan.graph_json)


@router.get("/{scan_id}/report")
def download_report(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    scan = _owned_scan(db, scan_id, current_user)
    assets = db.query(Asset).filter(Asset.scan_id == scan_id).all()
    asset_payload = []
    for a in assets:
        asset_payload.append(
            {
                "ip_address": a.ip_address,
                "hostname": a.hostname,
                "services": [
                    {
                        "port": s.port,
                        "protocol": s.protocol,
                        "service_name": s.service_name,
                    }
                    for s in a.services
                ],
            }
        )
    findings = (
        db.query(Finding).join(Asset).filter(Asset.scan_id == scan_id).all()
    )
    finding_payload = [
        {
            "title": f.title,
            "severity": f.severity,
            "confidence": f.confidence,
            "cve_id": f.cve_id,
            "evidence": f.evidence,
            "recommendation": f.recommendation,
        }
        for f in findings
    ]
    graph_summary = "No graph snapshot."
    if scan.graph_json:
        g = graph_from_json(scan.graph_json)
        graph_summary = (
            f"Nodes: {len(g.nodes)}; Edges: {len(g.edges)}; Paths: {len(g.paths)}. "
            + g.disclaimer
        )
    path = generate_scan_report(
        scan_id=scan.id,
        target=scan.target,
        status=scan.status,
        assets=asset_payload,
        findings=finding_payload,
        graph_summary=graph_summary,
    )
    data = path.read_bytes()
    return Response(
        content=data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="scan_{scan.id}.pdf"'
        },
    )
