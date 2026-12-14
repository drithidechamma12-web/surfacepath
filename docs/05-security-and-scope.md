# Security and scan scope

## Authorized use only

SurfacePath is for **authorized** assessments. Do not scan networks or hosts without permission.

## Default target policy

When `SCAN_ALLOW_PRIVATE_ONLY=true` (default), only these ranges are accepted:

- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`
- `127.0.0.0/8`

Public internet targets are rejected.

## AuthZ rules

- JWT required for all scan-related endpoints
- Users can only read/cancel/download their own scans
- Passwords stored with bcrypt; secrets live in `.env` only

## Client input safety

- Scan `profile` is an enum (`quick` | `standard`)
- Clients cannot pass raw Nmap arguments (injection prevention)
- Report paths are server-controlled under `reports/`

## Evidence language

Findings include severity, evidence, confidence, and recommendations. UI and PDF state limitations clearly.
