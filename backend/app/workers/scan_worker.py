from __future__ import annotations

import json
import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.session import SessionLocal
from backend.app.models import Asset, Finding, Scan, Service
from backend.app.services.cve_lookup import lookup_cves
from backend.app.services.exposure_rules import evaluate_host
from backend.app.services.graph_analyzer import build_graph, graph_to_json
from backend.app.services.nmap_scanner import hosts_to_json, run_nmap_scan
from backend.app.services.target_validator import validate_target
from backend.app.core.exceptions import AppError


def _set_progress(db: Session, scan: Scan, progress: int) -> None:
    scan.progress = progress
    db.commit()


def process_scan(db: Session, scan: Scan) -> None:
    settings = get_settings()
    scan.status = "running"
    scan.started_at = datetime.now(timezone.utc)
    scan.progress = 5
    scan.error_message = None
    db.commit()

    try:
        if scan.status == "cancelled":
            return
        try:
            validate_target(scan.target)
        except AppError as exc:
            raise RuntimeError(exc.message) from exc

        _set_progress(db, scan, 15)
        hosts = run_nmap_scan(scan.target, scan.profile)
        settings.scans_dir.mkdir(parents=True, exist_ok=True)
        artifact = settings.scans_dir / f"scan_{scan.id}.json"
        artifact.write_text(hosts_to_json(hosts), encoding="utf-8")
        _set_progress(db, scan, 40)

        # Clear previous results if re-run
        for asset in list(scan.assets):
            db.delete(asset)
        db.commit()

        asset_payload: list[dict] = []
        for host in hosts:
            db.refresh(scan)
            if scan.status == "cancelled":
                return
            asset = Asset(
                scan_id=scan.id,
                ip_address=host.ip_address,
                hostname=host.hostname,
                mac_address=host.mac_address,
            )
            db.add(asset)
            db.flush()
            services_out = []
            for svc in host.services:
                service = Service(
                    asset_id=asset.id,
                    port=int(svc["port"]),
                    protocol=str(svc.get("protocol") or "tcp"),
                    service_name=svc.get("service_name"),
                    product=svc.get("product"),
                    version=svc.get("version"),
                    state=str(svc.get("state") or "open"),
                )
                db.add(service)
                db.flush()
                services_out.append(
                    {
                        "id": service.id,
                        "port": service.port,
                        "protocol": service.protocol,
                        "service_name": service.service_name,
                        "product": service.product,
                        "version": service.version,
                        "state": service.state,
                    }
                )
            asset_payload.append(
                {
                    "id": asset.id,
                    "ip_address": asset.ip_address,
                    "hostname": asset.hostname,
                    "services": services_out,
                }
            )
        db.commit()
        _set_progress(db, scan, 60)

        # Exposure rules + CVE
        for asset_data in asset_payload:
            rules = evaluate_host(asset_data["services"])
            for rule in rules:
                service_id = None
                for s in asset_data["services"]:
                    if (
                        rule.service_port is not None
                        and s["port"] == rule.service_port
                        and s["protocol"] == (rule.service_protocol or "tcp")
                    ):
                        service_id = s["id"]
                        break
                finding = Finding(
                    asset_id=asset_data["id"],
                    service_id=service_id,
                    title=rule.title,
                    description=rule.description,
                    severity=rule.severity,
                    evidence=rule.evidence,
                    confidence=rule.confidence,
                    recommendation=rule.recommendation,
                    source=rule.source,
                )
                db.add(finding)

            for s in asset_data["services"]:
                cves = lookup_cves(db, s.get("product"), s.get("version"), limit=2)
                for cve in cves:
                    db.add(
                        Finding(
                            asset_id=asset_data["id"],
                            service_id=s["id"],
                            title=f"Possible CVE match: {cve.get('cve_id')}",
                            description=cve.get("description"),
                            severity="medium",
                            evidence=f"product={s.get('product')} version={s.get('version')}",
                            confidence=cve.get("confidence", "unverified"),
                            recommendation="Verify applicability before remediation prioritization.",
                            source="cve:nvd",
                            cve_id=cve.get("cve_id"),
                            references_json=json.dumps(cve.get("references") or []),
                        )
                    )
        db.commit()
        _set_progress(db, scan, 80)

        graph = build_graph(asset_payload)
        scan.graph_json = graph_to_json(graph)
        scan.status = "completed"
        scan.progress = 100
        scan.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        scan = db.query(Scan).filter(Scan.id == scan.id).first()
        if scan and scan.status != "cancelled":
            scan.status = "failed"
            scan.error_message = str(exc)[:2000]
            scan.completed_at = datetime.now(timezone.utc)
            db.commit()


def claim_next_scan(db: Session) -> Scan | None:
    scan = (
        db.query(Scan)
        .filter(Scan.status == "pending")
        .order_by(Scan.created_at.asc())
        .first()
    )
    return scan


def run_forever() -> None:
    settings = get_settings()
    print(f"SurfacePath scan worker started (poll={settings.worker_poll_seconds}s)")
    while True:
        db = SessionLocal()
        try:
            scan = claim_next_scan(db)
            if scan:
                print(f"Processing scan {scan.id} target={scan.target}")
                process_scan(db, scan)
                print(f"Finished scan {scan.id} status={scan.status}")
            else:
                time.sleep(settings.worker_poll_seconds)
        finally:
            db.close()
