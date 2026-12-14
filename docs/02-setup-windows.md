# Setup (Windows)

> **Full end-to-end guide (clone → venv → run):** see the root [README.md](../README.md).

## Fastest path

```powershell
cd d:\surfacepath   # or your clone path
.\scripts\setup.ps1
```

Then three terminals:

```powershell
.\scripts\start_api.ps1
.\scripts\start_worker.ps1
.\scripts\start_ui.ps1
```

- UI: http://localhost:5173  
- API docs: http://127.0.0.1:8000/docs  

For first demo, set `MOCK_NMAP=true` in `.env`.

## Manual steps (if you prefer)

### Prerequisites

1. Python 3.10+ on PATH  
2. Node.js 20+ (`node`, `npm`)  
3. [Nmap](https://nmap.org/download.html) + Npcap (or use mock mode)  
4. Git  

### Configure

```powershell
copy .env.example .env
notepad .env
```

### Python venv + packages

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
alembic upgrade head
```

### Frontend packages

```powershell
cd frontend
npm install
cd ..
```

### Run

```powershell
# Terminal 1
python -m uvicorn backend.app.main:app --reload --port 8000

# Terminal 2
python -m backend.scripts.run_worker

# Terminal 3
cd frontend
npm run dev
```

## Alembic

```powershell
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe change"
```

## Optional Docker (API + worker)

```powershell
copy .env.example .env
# set SECRET_KEY and MOCK_NMAP=true
docker compose up --build
```

Then run the UI locally with `npm run dev` in `frontend/`.

## Execution policy

If `Activate.ps1` is blocked:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
