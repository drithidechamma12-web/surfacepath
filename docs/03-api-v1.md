# API v1

Base URL: `http://127.0.0.1:8000/api/v1`  
Interactive docs: `http://127.0.0.1:8000/docs`

All scan/asset/finding/graph/report routes require `Authorization: Bearer <token>` except health, register, and login.

## Health

`GET /health`

```json
{ "status": "ok", "version": "1.0.0" }
```

## Auth

### Register

`POST /auth/register`

```json
{ "username": "alice", "email": "alice@example.com", "password": "secret123" }
```

### Login (JSON — used by the SPA)

`POST /auth/login`

```json
{ "username": "alice", "password": "secret123" }
```

Returns:

```json
{ "access_token": "<jwt>", "token_type": "bearer" }
```

### Token (OAuth2 form — Swagger /docs)

`POST /auth/token` — `application/x-www-form-urlencoded` with `username` and `password`.

### Me

`GET /auth/me` → current user profile.

## Scans

| Method | Path | Notes |
|--------|------|-------|
| POST | `/scans` | Body: `{ "target": "192.168.1.0/24", "profile": "quick" }` → 202 |
| GET | `/scans` | History for current user |
| GET | `/scans/{id}` | Detail + status/progress |
| POST | `/scans/{id}/cancel` | Cancel pending/running |
| GET | `/scans/{id}/assets` | Discovered hosts |
| GET | `/scans/{id}/findings` | Exposures |
| GET | `/scans/{id}/graph` | Nodes, edges, paths |
| GET | `/scans/{id}/report` | PDF download |

`profile` is `quick` or `standard` only — raw Nmap args are never accepted from clients.

## Assets / findings

| Method | Path |
|--------|------|
| GET | `/assets/{id}` |
| GET | `/findings/{id}` |

## Errors

Problem details return JSON `{ "detail": "..." }` with appropriate HTTP status (400, 401, 403, 404, 409, 422).
