# Overview

SurfacePath is an authorized network assessment platform that brings asset discovery, port/service detection, exposure analysis, attack-path mapping, history, and PDF reporting into one application.

## Why it exists

Assessors often juggle separate tools for discovery, service fingerprinting, vulnerability research, and reporting. SurfacePath organizes these into a single authenticated workflow with clear evidence and limitation labels.

## v1.0.0 scope

**In scope**

- JWT auth (register / login / me)
- Authorized target validation (private ranges by default)
- Background scan jobs + worker
- Nmap discovery and service detection (mock mode for demos)
- Rule-based exposures + optional NVD CVE enrichment
- NetworkX graph and possible paths
- Scan history and PDF reports
- React multi-page UI

**Out of scope (post-v1)**

- Exploit frameworks / Metasploit
- Multi-tenant org RBAC
- Kubernetes / HA production
- Celery/Redis job broker

## Honesty principles

1. Discovery ≠ vulnerability.
2. Graph path ≠ confirmed exploit route.
3. CVE hits are candidates until verified.

## Related docs

- [01-architecture.md](01-architecture.md)
- [03-api-v1.md](03-api-v1.md)
- [05-security-and-scope.md](05-security-and-scope.md)
