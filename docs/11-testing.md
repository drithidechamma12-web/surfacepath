# Testing guide (red → green)

SurfacePath uses a structured pytest suite. Agents and developers follow **red-green-refactor** for every behavior change.

## Layout

```text
backend/tests/
  conftest.py          # shared fixtures
  unit/                # fast, isolated
  integration/         # HTTP + DB
  e2e/                 # full mock-Nmap pipeline
  regression/          # contracts + security locks
```

## Markers

| Marker | Meaning |
|--------|---------|
| `unit` | No HTTP client required |
| `integration` | FastAPI TestClient + SQLite |
| `e2e` | Create scan → worker → assets/findings/graph/PDF |
| `regression` | Must stay green across refactors |
| `backend` | All backend Python tests |

## Red-green workflow

1. **Red** — add a failing test that describes the intended behavior.
2. **Green** — implement until that test passes.
3. **Refactor** — improve code; keep the suite green.
4. **Regression** — if you change a public response field or security rule, update/add a regression test in the same PR.

### Example (new exposure rule)

```powershell
# 1) Write failing unit test in backend/tests/unit/test_exposure_rules.py
pytest backend/tests/unit/test_exposure_rules.py -q   # expect RED

# 2) Implement rule in backend/app/services/exposure_rules.py
pytest backend/tests/unit/test_exposure_rules.py -q   # expect GREEN

# 3) Broader check
pytest -m "unit or integration" -q
```

## Commands

From repo root with venv active:

```powershell
$env:PYTHONPATH = (Get-Location).Path

pytest -q                          # all
pytest -m unit -q                  # unit only
pytest -m integration -q
pytest -m e2e -q
pytest -m regression -q
pytest -m backend -q

# helper script
powershell -File scripts/run_tests.ps1
powershell -File scripts/run_tests.ps1 -Marker unit
```

## Fixtures

- `client` — TestClient with in-memory SQLite
- `db_session` — shared SQLAlchemy session
- `auth_header` / `second_auth_header` — JWT for two users
- `register_user` — helper to create accounts

`MOCK_NMAP=true` and `SCAN_ALLOW_PRIVATE_ONLY=true` are forced in `conftest.py`.

## Agent rule

See `.cursor/rules/testing-tdd.mdc` (always apply). New features without matching tests are incomplete.
