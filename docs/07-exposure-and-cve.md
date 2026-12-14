# Exposure analysis and CVE

## Rule engine

Local rules inspect open ports and service banners. Examples:

- High-risk ports (Telnet 23, FTP 21, SMB 445, etc.)
- Weak/anonymous indicators in service names or products

Each finding records evidence, severity, confidence, and recommendation.

## CVE enrichment

- Optional NVD API via `httpx`
- Results cached in `CveCache`
- Matches are labeled **unverified** until a human confirms
- Missing `NVD_API_KEY` still allows anonymous NVD access with stricter rate limiting

## What we never claim

Rule hits and CVE candidates are **potential** exposures, not confirmed exploits.
