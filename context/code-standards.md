# Code Standards — AI Sales Assistant

## General

- Python 3.12, with type hints on every function
- Small functions with one job; no clever code
- Endpoints validate input and call a service; logic lives in services
- Remove unused code and imports; no commented-out code

## Boundaries

- Only `app/llm/` creates chat or embedding models
- Only `app/retrieval/` talks to Pinecone
- Only `app/db/` opens database connections
- `app/sql_safety/` never calls an LLM, the network or the database
- Services receive what they need as arguments, so tests can pass in fakes

## Naming

- Files, functions and variables: `snake_case`
- Classes: `PascalCase`; constants: `UPPER_CASE`

## Configuration

- All settings load once, through one Pydantic settings class
- The app stops at startup with a clear message if a required setting is missing
- Never hard-code keys, model names, dates or store names

## LLM usage

- Temperature 0 where the model supports it
- When code needs to read the reply, use structured output checked by
  Pydantic; never pull values out of text with regex
- Every call has a timeout and a limited number of retries
- Prompts live in `app/prompts/`, never inside service code
- Treat every LLM reply as untrusted input

## Database

- Use parameters for values; never build SQL by joining strings
- LLM-generated SQL runs only through the read-only connection, after
  `app/sql_safety/`
- Always close connections, using context managers
- Date ranges include the start and exclude the end:
  `>= '2026-11-01' AND < '2026-12-01'`
- Convert `Decimal` and date values before turning rows into JSON
- Endpoints that use the database are plain `def`, not `async def`

## Errors

- Use custom exceptions, turned into the standard error response in one place
- No empty `except` blocks, and never return `None` to hide a failure
- Never show users stack traces, keys or raw database errors

## Logging

- One structured log line per request: `request_id`, route, SQL, total time,
  token usage, result
- Never log keys or connection strings

## Testing

- `pytest`; every spec adds tests for success and failure cases
- Unit tests use fake LLM and Pinecone clients: no network, no cost
- Database tests run against a real Postgres, not a fake one
- `app/sql_safety/` needs tests for harmful queries as well as valid ones
- Evals call the real LLM, so they run by command and not in CI
- Ruff and pytest must pass before a spec is done
