# Scanning and jobs

## Job lifecycle

1. API creates `Scan` with status `pending`
2. Worker claims it (`running`), sets `started_at`
3. Pipeline stages update `progress` (0–100)
4. Success → `completed` + `completed_at`
5. Error → `failed` + `error_message`
6. Cancel request → `cancelled` if still pending/running

## Worker

```powershell
python -m backend.scripts.run_worker
```

Poll interval: `WORKER_POLL_SECONDS` (default 2).

## Pipeline stages

1. Validate target (again in worker)
2. Host discovery (Nmap or mock)
3. Port/service detection
4. Persist assets/services
5. Exposure rules
6. CVE enrichment
7. Graph build + snapshot
8. Mark completed

## Artifacts

Raw Nmap-like JSON is written under `scans/scan_{id}.json`.

## Mock mode

`MOCK_NMAP=true` returns synthetic hosts/services so demos work without Nmap privileges.
