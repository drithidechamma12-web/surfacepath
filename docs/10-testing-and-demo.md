# Testing and demo

## Automated tests

Full guide: [11-testing.md](11-testing.md) (unit / integration / e2e / regression + red-green workflow).

```powershell
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
pytest -q
# or: powershell -File scripts/run_tests.ps1 -Marker unit
```

Covers auth, target validator, exposure rules, graph builder, ownership, API contracts, and full mock-Nmap pipeline.

## Manual demo (lab / localhost only)

1. Start API, worker (`MOCK_NMAP=true`), frontend
2. Register a user and log in
3. Create scan for `127.0.0.1` with profile `quick`
4. Watch status move pending → running → completed
5. Open assets, findings, graph
6. Download PDF

## Security demo checks

- Public IP target rejected
- User A cannot read User B scan
- Cancel works on pending scan
