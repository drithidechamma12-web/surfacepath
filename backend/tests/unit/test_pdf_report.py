"""Unit tests: PDF report generation."""

from pathlib import Path

import pytest

from backend.app.services.pdf_report import generate_scan_report


@pytest.mark.unit
@pytest.mark.backend
def test_generate_pdf_bytes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from backend.app.core import config

    monkeypatch.setenv("MOCK_NMAP", "true")
    config.get_settings.cache_clear()
    settings = config.get_settings()
    monkeypatch.setattr(settings, "reports_dir", tmp_path)

    path = generate_scan_report(
        scan_id=42,
        target="127.0.0.1",
        status="completed",
        assets=[
            {
                "ip_address": "127.0.0.1",
                "hostname": "demo",
                "services": [{"port": 22, "protocol": "tcp", "service_name": "ssh"}],
            }
        ],
        findings=[
            {
                "title": "Telnet exposed",
                "severity": "critical",
                "confidence": "high",
                "cve_id": None,
                "evidence": "port=23",
                "recommendation": "Disable telnet",
            }
        ],
        graph_summary="Nodes: 2; disclaimer text",
    )
    assert path.exists()
    assert path.suffix == ".pdf"
    assert path.stat().st_size > 100
    config.get_settings.cache_clear()
