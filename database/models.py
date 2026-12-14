"""Compatibility shim — prefer backend.app.models."""

from backend.app.models import Asset, CveCache, Finding, Scan, Service, User

__all__ = ["User", "Scan", "Asset", "Service", "Finding", "CveCache"]
