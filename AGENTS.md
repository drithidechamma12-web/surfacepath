# Agent instructions — SurfacePath

## Testing is mandatory (red → green)

When developing or changing behavior:

1. Write/update the failing test first (`backend/tests/{unit|integration|e2e|regression}/`).
2. Implement until green.
3. Run the matching marker suite; run full `pytest -q` before saying the task is done.

Rules live in:

- `.cursor/rules/testing-tdd.mdc` (always)
- `.cursor/rules/backend-python.mdc`
- `.cursor/rules/frontend-react.mdc`

Details: [docs/11-testing.md](docs/11-testing.md)
