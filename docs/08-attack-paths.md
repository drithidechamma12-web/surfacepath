# Attack paths (NetworkX)

## Purpose

Represent assets and plausible relationships so assessors can explore possible paths. Paths are **hypothetical** and labeled with assumptions.

## Heuristics (v1)

- Assets from the same scan share a segment edge when in the same /24
- Services with high-risk ports create weighted edges from a virtual “attacker” entry node to that asset
- Paths are shortest-path style routes from entry → asset(s)

## API shape

`GET /api/v1/scans/{id}/graph` returns:

- `nodes` — id, label, kind
- `edges` — source, target, label, assumption
- `paths` — ordered node ids + assumption text

## Disclaimer

A path in the graph is not proof of exploitability.
