# Feature Spec 01 — Setup

## Goal

A FastAPI app that starts, connects to Postgres, reports its health, and is
checked by CI on every push. No business features.

## Scope

- Python 3.12 virtual environment in `.venv`
- `requirements.txt`: fastapi, uvicorn, pydantic-settings, sqlalchemy,
  psycopg[binary]
- `requirements-dev.txt`: pytest, httpx, ruff
- Exact versions pinned in both files
- `docker-compose.yml`, `.env.example`, Ruff and pytest configuration
- `app/` with `main.py`, `api/`, `db/`, a settings module, an errors module
  and a logging module
- GitHub Actions workflow
- `context/progress-tracker.md`

## Out of scope

- Tables and seed data (spec 02)
- `app/sql_safety/`: do not create this folder
- LLM, Pinecone and Prophet packages or settings; each is added by the spec
  that first uses it

## Database

- Postgres 17 in Docker Compose, with a named volume and a health check
- Host port 5433, to avoid clashing with other local Postgres containers
- Two databases: `sales_assistant` and `sales_assistant_test`. An init script
  creates the test database.
- Connections use SQLAlchemy with psycopg and a 3-second connection timeout

## Settings

- `DATABASE_URL`: required; format `postgresql+psycopg://...`
- `POSTGRES_PASSWORD`: used by Docker Compose
- `TEST_DATABASE_URL`: used only by tests
- Loaded from environment variables, or from `.env` locally
- `.env.example` lists all three with placeholder values

## Endpoint: `GET /health`

- Database reachable: 200 with `{"status": "ok", "database": "ok"}`
- Database unreachable: 503 in the standard error shape, with `error_code`
  `database_unavailable`
- The app must start even when the database is down

## Errors and logging

- Every request gets a `request_id`, also returned in the `X-Request-ID`
  header
- Validation errors, known errors and unexpected errors all return
  `error_code`, `message` and `request_id`
- One JSON log line per request: `request_id`, method, path, status and time
  taken

## CI

- Runs on every push and pull request, using Python 3.12
- Starts a Postgres 17 service and sets the database URLs as environment
  variables
- Runs `ruff check .` and `pytest`
- Uses the current major versions of the official GitHub actions

## Tests

- Health returns 200 with a real database
- Health returns 503 when the database is unreachable
- A missing `DATABASE_URL` gives a clear startup error
- An unexpected error returns the standard shape without internal details
- Tests refuse to run if the test database name does not end in `_test`

## Acceptance criteria

- [ ] `docker compose up -d` starts a healthy Postgres
- [ ] `uvicorn app.main:app --reload` starts the app
- [ ] `/health` returns 200, then 503 after Postgres is stopped, then 200
      after it is started again, without restarting the app
- [ ] `ruff check .` and `pytest` pass locally and in CI
- [ ] `.env` is not tracked by git
- [ ] `context/progress-tracker.md` has a short entry for spec 01
