# Contributing to SurfacePath

## Development setup

```powershell
# Windows
.\scripts\setup.ps1
.\scripts\start_api.ps1      # terminal 1
.\scripts\start_worker.ps1   # terminal 2
.\scripts\start_ui.ps1       # terminal 3
```

```bash
# Linux/macOS
chmod +x scripts/setup.sh
./scripts/setup.sh
```

## Red → green tests

1. Add a failing test under `backend/tests/{unit|integration|e2e|regression}/`
2. Implement the smallest fix
3. Run `pytest -q` (or `scripts/run_tests.ps1`)

See [docs/11-testing.md](docs/11-testing.md) and `.cursor/rules/testing-tdd.mdc`.

## Pull request checklist

- [ ] Tests added/updated for the change
- [ ] `pytest -q` passes
- [ ] No secrets committed (`.env` is gitignored)
- [ ] Docs updated if API or setup changed
- [ ] Only scan authorized / private targets in demos
