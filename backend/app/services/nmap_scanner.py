from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from backend.app.core.config import get_settings


@dataclass
class HostResult:
    ip_address: str
    hostname: str | None
    mac_address: str | None
    services: list[dict[str, Any]]


def _mock_scan(target: str, profile: str) -> list[HostResult]:
    """Synthetic results for demos without Nmap privileges."""
    base_ip = target.split("/")[0]
    if base_ip.endswith(".0"):
        base_ip = base_ip[:-1] + "1"
    hosts = [
        HostResult(
            ip_address=base_ip,
            hostname="demo-host",
            mac_address=None,
            services=[
                {
                    "port": 22,
                    "protocol": "tcp",
                    "service_name": "ssh",
                    "product": "OpenSSH",
                    "version": "8.9",
                    "state": "open",
                },
                {
                    "port": 80,
                    "protocol": "tcp",
                    "service_name": "http",
                    "product": "nginx",
                    "version": "1.18.0",
                    "state": "open",
                },
                {
                    "port": 23,
                    "protocol": "tcp",
                    "service_name": "telnet",
                    "product": "telnetd",
                    "version": "0.17",
                    "state": "open",
                },
            ],
        )
    ]
    if profile == "standard":
        hosts.append(
            HostResult(
                ip_address="127.0.0.2" if base_ip.startswith("127.") else base_ip.rsplit(".", 1)[0] + ".2",
                hostname="demo-db",
                mac_address=None,
                services=[
                    {
                        "port": 445,
                        "protocol": "tcp",
                        "service_name": "microsoft-ds",
                        "product": "Samba",
                        "version": "4.15",
                        "state": "open",
                    },
                    {
                        "port": 3306,
                        "protocol": "tcp",
                        "service_name": "mysql",
                        "product": "MySQL",
                        "version": "5.7",
                        "state": "open",
                    },
                ],
            )
        )
    return hosts


def run_nmap_scan(target: str, profile: str = "quick") -> list[HostResult]:
    settings = get_settings()
    if settings.mock_nmap:
        return _mock_scan(target, profile)

    try:
        import nmap  # type: ignore
    except ImportError as exc:
        raise RuntimeError("python-nmap is not installed") from exc

    scanner = nmap.PortScanner()
    # Safe fixed argument sets only — never accept raw client args.
    if profile == "standard":
        arguments = "-sV -T4 --top-ports 100"
    else:
        arguments = "-sV -T4 --top-ports 20"

    scanner.scan(hosts=target, arguments=arguments)
    results: list[HostResult] = []
    for host in scanner.all_hosts():
        hostname = None
        try:
            hostname = scanner[host].hostname() or None
        except Exception:
            hostname = None
        mac = None
        if "addresses" in scanner[host] and "mac" in scanner[host]["addresses"]:
            mac = scanner[host]["addresses"]["mac"]
        services: list[dict[str, Any]] = []
        for proto in scanner[host].all_protocols():
            for port in scanner[host][proto].keys():
                info = scanner[host][proto][port]
                services.append(
                    {
                        "port": int(port),
                        "protocol": proto,
                        "service_name": info.get("name"),
                        "product": info.get("product") or None,
                        "version": info.get("version") or None,
                        "state": info.get("state", "unknown"),
                    }
                )
        results.append(
            HostResult(
                ip_address=host,
                hostname=hostname,
                mac_address=mac,
                services=services,
            )
        )
    return results


def hosts_to_json(hosts: list[HostResult]) -> str:
    return json.dumps([asdict(h) for h in hosts], indent=2)
