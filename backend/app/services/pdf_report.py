from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from backend.app.core.config import get_settings


def generate_scan_report(
    *,
    scan_id: int,
    target: str,
    status: str,
    assets: list[dict],
    findings: list[dict],
    graph_summary: str,
) -> Path:
    settings = get_settings()
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    out = settings.reports_dir / f"scan_{scan_id}.pdf"

    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out), pagesize=letter)
    story = [
        Paragraph("SurfacePath Scan Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Scan ID: {scan_id}", styles["Normal"]),
        Paragraph(f"Target: {target}", styles["Normal"]),
        Paragraph(f"Status: {status}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph(
            "Disclaimer: Discovery and service detection do not prove vulnerabilities. "
            "Graph paths are not proof of exploitability. CVE matches are unverified candidates.",
            styles["Italic"],
        ),
        Spacer(1, 16),
        Paragraph("Assets", styles["Heading2"]),
    ]

    if not assets:
        story.append(Paragraph("No assets discovered.", styles["Normal"]))
    for a in assets:
        services = ", ".join(
            f"{s.get('port')}/{s.get('protocol')}" for s in a.get("services", [])
        ) or "none"
        story.append(
            Paragraph(
                f"{a.get('ip_address')} ({a.get('hostname') or 'n/a'}) — services: {services}",
                styles["Normal"],
            )
        )

    story.append(Spacer(1, 12))
    story.append(Paragraph("Findings", styles["Heading2"]))
    if not findings:
        story.append(Paragraph("No findings recorded.", styles["Normal"]))
    for f in findings:
        story.append(
            Paragraph(
                f"[{f.get('severity')}] {f.get('title')} "
                f"(confidence={f.get('confidence')}, cve={f.get('cve_id') or 'n/a'})",
                styles["Normal"],
            )
        )
        if f.get("evidence"):
            story.append(Paragraph(f"Evidence: {f['evidence']}", styles["Normal"]))
        if f.get("recommendation"):
            story.append(
                Paragraph(f"Recommendation: {f['recommendation']}", styles["Normal"])
            )
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 12))
    story.append(Paragraph("Attack path summary", styles["Heading2"]))
    story.append(Paragraph(graph_summary.replace("\n", "<br/>"), styles["Normal"]))

    doc.build(story)
    return out
