"""Unit tests: exposure rule engine."""

import pytest

from backend.app.services.exposure_rules import evaluate_host


@pytest.mark.unit
@pytest.mark.backend
def test_telnet_and_smb_rules_fire() -> None:
    findings = evaluate_host(
        [
            {
                "port": 23,
                "protocol": "tcp",
                "service_name": "telnet",
                "product": "telnetd",
                "state": "open",
            },
            {
                "port": 445,
                "protocol": "tcp",
                "service_name": "microsoft-ds",
                "product": "Samba",
                "state": "open",
            },
        ]
    )
    titles = {f.title for f in findings}
    assert any("Telnet" in t for t in titles)
    assert any("SMB" in t for t in titles)
    assert all(f.evidence for f in findings)
    assert all(f.confidence for f in findings)


@pytest.mark.unit
@pytest.mark.backend
def test_closed_ports_ignored() -> None:
    findings = evaluate_host(
        [{"port": 23, "protocol": "tcp", "service_name": "telnet", "state": "closed"}]
    )
    assert findings == []


@pytest.mark.unit
@pytest.mark.backend
def test_anonymous_banner_rule() -> None:
    findings = evaluate_host(
        [
            {
                "port": 21,
                "protocol": "tcp",
                "service_name": "ftp",
                "product": "anonymous ftp",
                "state": "open",
            }
        ]
    )
    assert any("Anonymous" in f.title for f in findings)


@pytest.mark.unit
@pytest.mark.backend
def test_deduplicates_same_title_port() -> None:
    services = [
        {
            "port": 23,
            "protocol": "tcp",
            "service_name": "telnet",
            "product": "telnet",
            "state": "open",
        }
    ]
    findings = evaluate_host(services)
    titles_ports = [(f.title, f.service_port) for f in findings]
    assert len(titles_ports) == len(set(titles_ports))
