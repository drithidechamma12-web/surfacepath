# Versioning

## Application version

SurfacePath uses SemVer (`MAJOR.MINOR.PATCH`), exposed as:

- `APP_VERSION` in `.env`
- OpenAPI `info.version`
- `CHANGELOG.md`
- `frontend/package.json` version

## API versioning

Public HTTP API is namespaced by URL path:

- Current: `/api/v1/...`
- Breaking changes require `/api/v2/...`
- Additive fields in existing JSON responses are allowed within v1 and noted in CHANGELOG

## Compatibility rules

1. Do not remove or rename v1 fields without a major API bump
2. New optional query params and response fields are non-breaking
3. Deprecations are announced in CHANGELOG before removal in the next major API version
