# Project Overview — AI Sales Assistant

## Goal

A backend that lets store managers ask sales questions in plain English and
get correct answers from a PostgreSQL database. Runs on generated dummy data.

## Development approach

Spec-driven and eval-driven. Specs are locked before code is generated. Every
spec has acceptance criteria and tests. Changes to prompts, models or
retrieval must be measured against the eval set.

## Tech stack + why

- **FastAPI** — typed API with request validation
- **PostgreSQL** — sales data, forecasts and conversation history
- **LangChain** — LLM chains, structured output, swappable provider
- **Gemini** — default LLM and embeddings; model names come from config
- **Pinecone** — retrieves similar question/SQL examples for the prompt
- **Prophet** — per-store daily sales forecasts
- **pytest + GitHub Actions** — tests and lint on every push

## Locked v1 scope (one spec each, in build order)

1. Setup: FastAPI, Docker Postgres, config, CI
2. Schema and seed data: 4 stores, 2 years of sales ending yesterday
3. SQL safety: single-SELECT check, schema validation, read-only database
   user, query timeout, row limit
4. Text-to-SQL: generate, validate, run, retry once on error, answer
5. Eval set: 15+ questions with known answers and an accuracy report
6. Example retrieval with Pinecone, with eval scores before and after
7. Question routing: sales, forecast, comparison, general
8. Follow-up questions, with history kept separate per session
9. Forecasting: Prophet per store, tested on held-out data vs. a baseline
10. Comparison: LLM extracts the periods, Python calculates the change
11. README, architecture diagram, cleanup

## System-wide requirements

- The current date is passed in per request, never hard-coded
- Every failure returns a clear error, never an empty answer
- LLM-generated SQL never runs with write permissions
- If Pinecone is down, fall back to fixed examples
- Each request logs its route, SQL, latency and token usage

## Rejected approaches

- Similarity search for follow-up context: follow-ups depend on the most
  recent messages, not the most similar ones
- Letting the LLM calculate percentages

## Future scope (not v1)

- Web UI and deployment
- Authentication and per-store access control
- Schema retrieval for larger databases
- Streaming answers, caching, monitoring dashboard
