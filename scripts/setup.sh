#!/usr/bin/env bash
# One-shot local setup for SurfacePath (Linux/macOS)
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== SurfacePath setup =="

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3.10+ required" >&2
  exit 1
fi

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env — edit SECRET_KEY (set MOCK_NMAP=true for demos)."
fi

if [[ ! -d venv ]]; then
  python3 -m venv venv
fi

./venv/bin/python -m pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

export PYTHONPATH="$(pwd)"
./venv/bin/alembic upgrade head

if ! command -v npm >/dev/null 2>&1; then
  echo "npm required (Node.js 20+)" >&2
  exit 1
fi
(cd frontend && npm install)

echo ""
echo "Setup complete."
echo "Run API:    export PYTHONPATH=\$(pwd) && ./venv/bin/python -m uvicorn backend.app.main:app --reload --port 8000"
echo "Run worker: export PYTHONPATH=\$(pwd) && ./venv/bin/python -m backend.scripts.run_worker"
echo "Run UI:     (cd frontend && npm run dev)"
