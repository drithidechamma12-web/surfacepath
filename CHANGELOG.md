# Changelog

All notable changes to SurfacePath are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-03-14

### Added
- FastAPI backend with `/api/v1` versioning
- JWT authentication (register, login, me)
- DB-backed scan jobs and Windows-friendly worker
- Nmap discovery, port, and service detection (with mock mode)
- Rule-based exposure analysis and NVD CVE enrichment with cache
- NetworkX attack-path graph snapshots
- PDF report generation (ReportLab)
- React + Vite + TypeScript multi-page UI
- Project documentation under `docs/`
- Structured test suites: unit, integration, e2e, regression (pytest markers)
- Red-green TDD agent rules (`.cursor/rules/testing-tdd.mdc`, `AGENTS.md`)
- `scripts/run_tests.ps1` test runner
- Setup/start helper scripts (`scripts/setup.ps1`, `setup.sh`, `start_*.ps1`)
- Optional Docker Compose stack for API + worker
- Swagger-friendly `POST /api/v1/auth/token` form login
- CONTRIBUTING.md

## [0.1.0] - 2026-03-14

### Added
- Initial environment scaffolding and project structure
