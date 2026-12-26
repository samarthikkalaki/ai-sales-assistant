# CLAUDE.md

## What this project is

A FastAPI backend that answers plain-English sales questions using
LLM-generated SQL, example retrieval and sales forecasts.

## Read before any work, in this order

1. `context/project-overview.md`
2. `context/architecture-context.md`
3. `context/code-standards.md`
4. `context/ai-workflow-rules.md`
5. `context/progress-tracker.md`, if it exists
6. The current spec in `context/feature-specs/`

## Rules that always apply

- Never read, write, print, copy or delete `.env`
- Never commit, push or merge
- Never write or edit code in `app/sql_safety/`
- Never change tests or eval answers to get a better result
- Plan first and wait for approval; build one spec, then stop
- If something is unclear or outside the spec, ask

## Commands

- Start the database: `docker compose up -d`
- Create or update the tables: `alembic upgrade head`
- Seed dummy sales: `python -m jobs.seed` (replaces all sales;
  `--end-date YYYY-MM-DD` is optional)
- Run the app: `uvicorn app.main:app --reload`
- Lint: `ruff check .`
- Test: `pytest`
