from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class RuleFinding:
    title: str
    description: str
    severity: str
    evidence: str
    confidence: str
    recommendation: str
    source: str
    service_port: int | None = None
    service_protocol: str | None = None


RISKY_PORTS: dict[int, tuple[str, str, str]] = {
    21: ("FTP service exposed", "high", "Disable FTP or require FTPS/SFTP; block from untrusted networks."),
    23: ("Telnet service exposed", "critical", "Disable Telnet; use SSH instead."),
    69: ("TFTP service exposed", "high", "Disable TFTP unless required; restrict access."),
    135: ("MSRPC endpoint mapper exposed", "medium", "Restrict RPC exposure; filter with host firewall."),
    139: ("NetBIOS session service exposed", "medium", "Disable NetBIOS if unused; segment SMB."),
    445: ("SMB service exposed", "high", "Restrict SMB; patch and disable SMBv1."),
    1433: ("MSSQL exposed", "high", "Do not expose DB to broad networks; require auth and TLS."),
    3306: ("MySQL/MariaDB exposed", "high", "Bind DB to localhost/private VLAN; require strong auth."),
    3389: ("RDP exposed", "high", "Restrict RDP; use VPN and MFA where possible."),
    5900: ("VNC exposed", "high", "Disable VNC or tunnel over SSH/VPN with strong auth."),
    6379: ("Redis exposed", "critical", "Bind Redis to localhost; enable AUTH; never expose publicly."),
    27017: ("MongoDB exposed", "critical", "Require auth; bind to private interfaces only."),
}


def evaluate_host(services: list[dict[str, Any]]) -> list[RuleFinding]:
    findings: list[RuleFinding] = []
    for svc in services:
        port = int(svc.get("port", 0))
        state = (svc.get("state") or "").lower()
        if state and state != "open":
            continue
        name = (svc.get("service_name") or "").lower()
        product = (svc.get("product") or "").lower()
        version = svc.get("version") or ""

        if port in RISKY_PORTS:
            title, severity, rec = RISKY_PORTS[port]
            findings.append(
                RuleFinding(
                    title=title,
                    description=f"Open port {port}/{svc.get('protocol', 'tcp')} may increase attack surface.",
                    severity=severity,
                    evidence=f"port={port} service={name or 'unknown'} product={product or 'n/a'} version={version or 'n/a'}",
                    confidence="medium",
                    recommendation=rec,
                    source="rule:risky_port",
                    service_port=port,
                    service_protocol=str(svc.get("protocol") or "tcp"),
                )
            )

        if "anonymous" in name or "anonymous" in product:
            findings.append(
                RuleFinding(
                    title="Anonymous access indicator in service banner",
                    description="Service metadata suggests anonymous or unauthenticated access may be possible.",
                    severity="high",
                    evidence=f"service_name={name} product={product}",
                    confidence="low",
                    recommendation="Verify authentication requirements and disable anonymous access.",
                    source="rule:banner_anonymous",
                    service_port=port,
                    service_protocol=str(svc.get("protocol") or "tcp"),
                )
            )

        if name in {"telnet", "rlogin"} or "telnet" in product:
            findings.append(
                RuleFinding(
                    title="Cleartext remote login service",
                    description="Cleartext remote login protocols expose credentials on the wire.",
                    severity="critical",
                    evidence=f"service_name={name} product={product}",
                    confidence="high",
                    recommendation="Replace with SSH; disable cleartext remote shells.",
                    source="rule:cleartext_login",
                    service_port=port,
                    service_protocol=str(svc.get("protocol") or "tcp"),
                )
            )

    # Deduplicate by title+port
    seen: set[tuple[str, int | None]] = set()
    unique: list[RuleFinding] = []
    for f in findings:
        key = (f.title, f.service_port)
        if key in seen:
            continue
        seen.add(key)
        unique.append(f)
    return unique
