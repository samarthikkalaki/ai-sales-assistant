# Progress Tracker

## Spec 01 — Setup
- Status: verified locally 2026-12-26 (Ruff clean, 19 tests pass, `/health` 200/503/200); awaiting CI and human review
- Built: FastAPI app, `GET /health`, settings, standard errors, JSON request log, Docker Compose, CI
- Deviations: none
- Review fixes (logging): known errors log `error_code` and a safe `reason`; unexpected errors log only exception types and file:line, never messages
