# SurfacePath

**Intelligent Attack Surface Discovery, Exposure Analysis & Attack Path Mapping Platform**

SurfacePath helps authorized assessors discover network assets, identify open ports and services, evaluate potential exposures (rules + CVE enrichment), explore possible attack paths, and download PDF reports — in one authenticated workflow.

> **Safety:** Only scan systems and networks you are authorized to assess. By default, SurfacePath accepts **private/lab ranges only** (`10/8`, `172.16/12`, `192.168/16`, `127/8`).

---

## Table of contents

1. [Architecture](#architecture)
2. [Features](#features-v100)
3. [Tech stack](#tech-stack)
4. [Repository layout](#repository-layout)
5. [End-to-end setup guide (new users)](#end-to-end-setup-guide-new-users)
6. [Run the app (3 terminals)](#run-the-app-3-terminals)
7. [First-time walkthrough](#first-time-walkthrough)
8. [Environment variables](#environment-variables)
9. [Docker note](#docker-note)
10. [Tests](#tests-red--green)
11. [Troubleshooting](#troubleshooting)
12. [Documentation](#documentation)
13. [Limitations](#important-limitations)
14. [License](#license)

---

## Architecture

SurfacePath is a **monorepo** with three long-running pieces:

1. **API** — FastAPI app serving versioned JSON under `/api/v1`
2. **Worker** — background process that claims `pending` scans and runs Nmap → rules → CVE → graph
3. **Frontend** — React (Vite) SPA that talks to the API with JWT

```text
┌─────────────────┐     JWT Bearer      ┌──────────────────────────┐
│  React + Vite   │ ──────────────────► │  FastAPI  /api/v1        │
│  :5173          │ ◄────────────────── │  uvicorn :8000           │
└─────────────────┘   JSON / PDF        └────────────┬─────────────┘
                                                     │
                                                     ▼
                                            ┌────────────────┐
                                            │  SQLite DB     │
                                            │  users, scans, │
                                            │  assets, …     │
                                            └────────┬───────┘
                                                     │
                          claim pending scans        │
                                                     ▼
                                            ┌────────────────┐
                                            │  Scan worker   │
                                            │  Nmap / mock   │
                                            │  rules + CVE   │
                                            │  NetworkX      │
                                            └────────────────┘
```

### Request / scan flow

```text
User registers/logs in
        │
        ▼
POST /api/v1/scans  →  Scan(status=pending) saved in SQLite
        │
        ▼
Worker picks up job → running
        │
        ├─► validate target (private-only policy)
        ├─► Nmap discovery + service detection  (or MOCK_NMAP)
        ├─► save assets / services + scan artifact under scans/
        ├─► exposure rules + optional NVD CVE enrichment
        ├─► NetworkX graph snapshot on Scan.graph_json
        └─► status=completed (or failed)

UI polls GET /scans/{id} → assets, findings, graph, PDF report
```

### API surface (v1)

| Area | Endpoints |
|------|-----------|
| Health | `GET /api/v1/health` |
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Scans | `POST/GET /scans`, `GET /scans/{id}`, `POST /scans/{id}/cancel` |
| Results | `GET /scans/{id}/assets`, `/findings`, `/graph`, `/report` |
| Detail | `GET /assets/{id}`, `GET /findings/{id}` |

Interactive docs (when API is running): http://127.0.0.1:8000/docs

More detail: [docs/01-architecture.md](docs/01-architecture.md) · [docs/03-api-v1.md](docs/03-api-v1.md)

---

## Features (v1.0.0)

- User registration and JWT authentication
- Authorized target validation (private ranges by default)
- Background scan jobs (DB-backed worker, Windows-friendly)
- Nmap host discovery, ports, and service/version detection
- Rule-based exposure findings with evidence and confidence
- Optional NVD CVE enrichment (cached, rate-limited, labeled unverified)
- NetworkX graph and possible attack-path visualization
- Scan history and PDF reports
- React + Vite + TypeScript dashboard
SurfacePath v1 is an authorized network assessment app. You get one place to discover hosts, review services, flag possible exposures, view a path graph, keep history, and download a PDF.

---

## Tech stack

| Layer | Technology |
|-------|------------|
| API | FastAPI (`/api/v1`), Uvicorn |
| DB | SQLite + SQLAlchemy + Alembic |
| Scan | Nmap + python-nmap (optional mock mode) |
| Graph | NetworkX |
| Reports | ReportLab |
| UI | React, Vite, TypeScript |
| Worker | Polling process (`python -m backend.scripts.run_worker`) |
| Tests | pytest (unit / integration / e2e / regression) |

---

## Repository layout

```text
surfacepath/
├── README.md                 ← you are here
├── AGENTS.md                 ← agent / TDD rules
├── .env.example              ← copy to .env
├── requirements.txt          ← Python dependencies
├── alembic.ini + alembic/    ← DB migrations
├── backend/
│   ├── app/                  ← FastAPI application
│   │   ├── api/v1/           ← versioned routers
│   │   ├── core/             ← config, security
│   │   ├── db/ models/ schemas/ services/ workers/
│   │   └── main.py           ← create_app()
│   ├── scripts/run_worker.py
│   └── tests/                ← unit | integration | e2e | regression
├── frontend/                 ← React + Vite SPA
├── database/                 ← SQLite file location
├── reports/                  ← generated PDFs
├── scans/                    ← raw scan artifacts
├── docs/                     ← architecture, API, setup, testing
└── scripts/run_tests.ps1
```

---

## End-to-end setup guide (new users)

Follow these steps once on a new machine. Commands below are **PowerShell on Windows**. Linux/macOS notes are called out where they differ.

### Step 0 — Install prerequisites

| Tool | Version | Why | Install |
|------|---------|-----|---------|
| Git | any recent | clone the repo | https://git-scm.com |
| Python | **3.10+** | backend + worker | https://www.python.org/downloads/ (tick “Add to PATH”) |
| Node.js | **20+** (LTS) | frontend | https://nodejs.org |
| Nmap + Npcap | 7.x | real network scans | https://nmap.org/download.html |

Verify:

```powershell
git --version
python --version
node --version
npm --version
nmap --version
```

> **Demo without Nmap:** you can skip a working Nmap install and set `MOCK_NMAP=true` in `.env` (recommended for first run).

### Step 1 — Clone the repository

If the project is on GitHub/GitLab/Origin:

```powershell
git clone <YOUR_REPO_URL> surfacepath
cd surfacepath
```

If you already have the folder (e.g. `d:\surfacepath`):

```powershell
cd d:\surfacepath
```

### Step 2 — One-command setup (recommended)

**Windows:**

```powershell
.\scripts\setup.ps1
```

This will:

1. Create `.env` from `.env.example` (if missing)
2. Create `venv` and `pip install -r requirements.txt`
3. Run `alembic upgrade head`
4. Run `npm install` in `frontend/`

Then edit `.env` and set at least:

```env
SECRET_KEY=replace-with-a-long-random-string
MOCK_NMAP=true
```

**Linux/macOS:**

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
# then edit .env (SECRET_KEY + MOCK_NMAP=true)
```

**If PowerShell blocks scripts:**

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### Step 3 — Manual setup (alternative)

Only if you prefer not to use `setup.ps1` / `setup.sh`.

#### 3a. Environment file

```powershell
copy .env.example .env
notepad .env
```

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Signs JWT tokens — **change this** |
| `DATABASE_URL` | SQLite path (default is fine) |
| `MOCK_NMAP` | `true` = synthetic scan results (no Nmap needed) |
| `SCAN_ALLOW_PRIVATE_ONLY` | `true` blocks public internet targets |
| `NVD_API_KEY` | Optional; improves CVE rate limits |
| `CORS_ORIGINS` | Must include the Vite URL |

#### 3b. Python venv + packages

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
alembic upgrade head
```

Linux/macOS: `python3 -m venv venv && source venv/bin/activate` then same `pip` / `export PYTHONPATH="$(pwd)"` / `alembic upgrade head`.

#### 3c. Frontend packages

```powershell
cd frontend
npm install
cd ..
```

---

## Run the app (3 terminals)

You need **three processes**. Keep each terminal open.

### Easy start scripts (Windows)

```powershell
.\scripts\start_api.ps1       # Terminal 1 → :8000
.\scripts\start_worker.ps1    # Terminal 2 → scan jobs
.\scripts\start_ui.ps1        # Terminal 3 → :5173
```

### Manual start

#### Terminal 1 — API

```powershell
cd d:\surfacepath
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
python -m uvicorn backend.app.main:app --reload --port 8000
```

- Root: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/api/v1/health
- Swagger: http://127.0.0.1:8000/docs

#### Terminal 2 — Scan worker

```powershell
cd d:\surfacepath
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
python -m backend.scripts.run_worker
```

Without the worker, scans stay `pending` forever.

#### Terminal 3 — Frontend

```powershell
cd d:\surfacepath\frontend
npm run dev
```

Open: **http://localhost:5173**  
Vite proxies `/api` → `http://127.0.0.1:8000`.

---

## First-time walkthrough

1. Open http://localhost:5173  
2. **Register** a user → you are logged in  
3. **New scan** → target `127.0.0.1`, profile `quick`  
4. Open the scan detail page — status should move `pending` → `running` → `completed`  
5. Review **assets**, **findings**, open **Graph**, click **Download PDF**

CLI demo (API + worker must already be running):

```powershell
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
python -m backend.scripts.demo_localhost
```

---

## Environment variables

Copy from [`.env.example`](.env.example):

| Key | Default | Description |
|-----|---------|-------------|
| `SECRET_KEY` | (change me) | JWT signing secret |
| `DATABASE_URL` | `sqlite:///./database/surfacepath.db` | SQLAlchemy URL |
| `CORS_ORIGINS` | Vite localhost | Comma-separated allowed origins |
| `SCAN_ALLOW_PRIVATE_ONLY` | `true` | Block public targets |
| `JWT_EXPIRE_MINUTES` | `60` | Token lifetime |
| `NVD_API_KEY` | empty | Optional NVD API key |
| `MOCK_NMAP` | `false` | Use synthetic scan results |
| `WORKER_POLL_SECONDS` | `2` | Worker poll interval |
| `APP_VERSION` | `1.0.0` | Reported in health / OpenAPI |

---

## Docker (optional — API + worker)

Local venv setup is still the **simplest** path for Windows labs. Docker is available for API + worker:

```powershell
copy .env.example .env
# set SECRET_KEY=... and MOCK_NMAP=true
docker compose up --build
```

- API/docs: http://127.0.0.1:8000/docs  
- Worker starts automatically and shares the DB volume  

Run the UI on the host (recommended):

```powershell
cd frontend
npm install
npm run dev
```

Stop:

```powershell
docker compose down
```

> Real Nmap inside containers needs extra privileges/image packages. For demos keep `MOCK_NMAP=true`.

---

## Tests (red → green)

With venv active at repo root:

```powershell
$env:PYTHONPATH = (Get-Location).Path
pytest -q
# or
powershell -File scripts/run_tests.ps1
powershell -File scripts/run_tests.ps1 -Marker unit
```

| Suite | Command |
|-------|---------|
| All | `pytest -q` |
| Unit | `pytest -m unit -q` |
| Integration | `pytest -m integration -q` |
| E2E | `pytest -m e2e -q` |
| Regression | `pytest -m regression -q` |

See [docs/11-testing.md](docs/11-testing.md) and `.cursor/rules/testing-tdd.mdc`.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Activate.ps1` cannot be loaded | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `ModuleNotFoundError: backend` | Set `$env:PYTHONPATH = (Get-Location).Path` from **repo root** |
| Scans stuck on `pending` | Start the worker (Terminal 2) |
| `Nmap` / permission errors | Set `MOCK_NMAP=true` for demos, or install Nmap + Npcap and run terminal as needed |
| Frontend cannot reach API | API on `:8000`; CORS includes `http://localhost:5173`; Vite proxy `/api` |
| Public IP rejected | Expected when `SCAN_ALLOW_PRIVATE_ONLY=true` — use `127.0.0.1` or a private CIDR |
| Port 8000 / 5173 in use | Stop the other process or change ports |
| Empty DB / missing tables | Re-run `alembic upgrade head` from repo root with venv + PYTHONPATH |

---

## Documentation

| Doc | Description |
|-----|-------------|
| [docs/00-overview.md](docs/00-overview.md) | Purpose and v1 scope |
| [docs/01-architecture.md](docs/01-architecture.md) | Components and data flow |
| [docs/02-setup-windows.md](docs/02-setup-windows.md) | Extra Windows notes |
| [docs/03-api-v1.md](docs/03-api-v1.md) | API endpoint catalog |
| [docs/11-testing.md](docs/11-testing.md) | Red-green test suites |
| [docs/VERSIONING.md](docs/VERSIONING.md) | App and API version policy |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phases and post-v1 |
| [docs/step-by-step/](docs/step-by-step/) | Build guides |
| [AGENTS.md](AGENTS.md) | Agent development rules |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Dev setup and PR checklist |

---

## Important limitations

- Network discovery and service detection do **not** prove a vulnerability.
- A graph path is **not** proof that an attacker can exploit that route.
- CVE matches are enrichment candidates and are labeled with confidence.

---

## License

MIT — see [LICENSE](LICENSE).

---

## Success checklist

- [ ] Git / Python 3.10+ / Node 20+ installed (`python`, `node`, `npm` work)
- [ ] Repo cloned and `cd` into project root
- [ ] Ran `.\scripts\setup.ps1` (or manual venv + pip + alembic + npm)
- [ ] `.env` has a real `SECRET_KEY` and `MOCK_NMAP=true` for first demo
- [ ] API on `:8000` → `/api/v1/health` returns OK (`.\scripts\start_api.ps1`)
- [ ] Worker running (`.\scripts\start_worker.ps1`)
- [ ] UI on `:5173` (`.\scripts\start_ui.ps1`) → register → scan `127.0.0.1` → completed → PDF
- [ ] (Optional) `pytest -q` passes
