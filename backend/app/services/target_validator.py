import ipaddress

from backend.app.core.config import get_settings
from backend.app.core.exceptions import AppError

PRIVATE_NETWORKS = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
]


def _is_private_network(net: ipaddress.IPv4Network | ipaddress.IPv6Network) -> bool:
    if isinstance(net, ipaddress.IPv6Network):
        return net.is_private or net.is_loopback
    return any(net.subnet_of(p) or p.subnet_of(net) and net.prefixlen >= p.prefixlen for p in PRIVATE_NETWORKS) or net.is_private


def validate_target(target: str, *, private_only: bool | None = None) -> str:
    """Validate IP or CIDR. Raises AppError on invalid/disallowed targets."""
    settings = get_settings()
    if private_only is None:
        private_only = settings.scan_allow_private_only

    cleaned = target.strip()
    if not cleaned:
        raise AppError("Target is required", 400)

    try:
        if "/" in cleaned:
            net = ipaddress.ip_network(cleaned, strict=False)
        else:
            addr = ipaddress.ip_address(cleaned)
            net = ipaddress.ip_network(f"{addr}/{addr.max_prefixlen}", strict=False)
    except ValueError as exc:
        raise AppError(f"Invalid IP or CIDR: {cleaned}", 400) from exc

    if private_only:
        # Entire target must be contained in private space
        if isinstance(net, ipaddress.IPv4Network):
            if not any(net.subnet_of(p) for p in PRIVATE_NETWORKS):
                raise AppError(
                    "Public targets are blocked. Use a private/lab range or set "
                    "SCAN_ALLOW_PRIVATE_ONLY=false for authorized demos only.",
                    400,
                )
        elif not (net.is_private or net.is_loopback):
            raise AppError("Public IPv6 targets are blocked by policy.", 400)

    if net.num_addresses > 1024:
        raise AppError("Target range too large (max 1024 addresses for v1).", 400)

    return cleaned
