# Frontend

React + Vite + TypeScript SPA under `frontend/`.

## Pages

| Route | Page |
|-------|------|
| `/login` | Login |
| `/register` | Register |
| `/` | Dashboard |
| `/scans/new` | New scan |
| `/scans/:id` | Scan detail (polls while running) |
| `/scans/:id/graph` | Graph view |
| `/history` | Scan history |

## API client

`src/api/client.ts` talks to `/api/v1` (Vite proxies `/api` → `http://127.0.0.1:8000`).

## Auth

JWT stored in `localStorage`. Protected routes redirect to `/login`.

## Visual direction

Slate/teal technical theme via CSS variables — not generic purple-on-white.
