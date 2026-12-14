"""Unit tests: mock Nmap scanner path."""

import pytest

from backend.app.services.nmap_scanner import hosts_to_json, run_nmap_scan


@pytest.mark.unit
@pytest.mark.backend
def test_mock_quick_scan_returns_host_with_services(monkeypatch: pytest.MonkeyPatch) -> None:
    from backend.app.core import config

    monkeypatch.setenv("MOCK_NMAP", "true")
    config.get_settings.cache_clear()
    hosts = run_nmap_scan("127.0.0.1", profile="quick")
    assert len(hosts) >= 1
    assert hosts[0].ip_address
    assert any(s["port"] == 23 for s in hosts[0].services)
    raw = hosts_to_json(hosts)
    assert "127.0.0.1" in raw or hosts[0].ip_address in raw
    config.get_settings.cache_clear()


@pytest.mark.unit
@pytest.mark.backend
def test_mock_standard_scan_adds_second_host(monkeypatch: pytest.MonkeyPatch) -> None:
    from backend.app.core import config

    monkeypatch.setenv("MOCK_NMAP", "true")
    config.get_settings.cache_clear()
    hosts = run_nmap_scan("192.168.1.0/24", profile="standard")
    assert len(hosts) >= 2
    config.get_settings.cache_clear()
