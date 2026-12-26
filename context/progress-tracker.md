# Progress Tracker

## Spec 01 — Setup
- Status: verified locally 2026-12-26 (Ruff clean, 19 tests pass, `/health` 200/503/200); awaiting CI and human review
- Built: FastAPI app, `GET /health`, settings, standard errors, JSON request log, Docker Compose, CI
- Deviations: none
- Review fixes (logging): known errors log `error_code` and a safe `reason`; unexpected errors log only exception types and file:line, never messages

## Spec 02 — Schema and seed data
- Status: verified locally 2026-12-26 (Ruff clean, 45 tests pass, seed about 2s); awaiting CI and human review
- Built: `o_site` and `sales_txn` models and migration (Alembic in `app/db/migrations/`), `python -m jobs.seed`
- Choices: seed values in `jobs/seed_data.py`; store table figures are bill counts at 2024-01-01; Diwali rush excludes Diwali day
- Deviations: none
