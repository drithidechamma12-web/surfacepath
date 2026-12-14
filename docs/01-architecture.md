# Architecture

## Components

| Component | Role |
|-----------|------|
| React SPA | Auth UI, dashboard, scan forms, graphs, history |
| FastAPI `/api/v1` | Versioned JSON API + PDF download |
| SQLite | Users, scans, assets, services, findings, CVE cache |
| Scan worker | Claims `pending` scans and runs the pipeline |
| Nmap | Host/port/service discovery |
| NetworkX | Relationship graph and path extraction |
| ReportLab | PDF reports |

## Data flow

```text
UI --JWT--> API --enqueue--> Scan(pending)
Worker --claim--> Scan(running)
Worker --> Nmap --> Assets/Services
Worker --> Rules + CVE --> Findings
Worker --> NetworkX --> graph_json
Worker --> Scan(completed|failed)
UI --poll--> Scan detail / assets / findings / graph / PDF
```

## Process model (Windows-friendly)

Scans are stored as rows with status `pending | running | completed | failed | cancelled`. A separate worker process polls for `pending` jobs. This avoids Celery/fork issues on Windows.

## Packages

- `backend/app` — application code
- `backend/scripts/run_worker.py` — worker entry
- `frontend/` — Vite React TypeScript SPA
- `docs/` — project documentation
