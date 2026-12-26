# Architecture Context — AI Sales Assistant

## Request flow: `POST /ask`

1. Validate the input: `question` and `session_id`.
2. Load the last 5 exchanges for this session from Postgres.
3. One LLM call returns two things: the full standalone question (rewritten
   only if it is a follow-up) and the route: `sales`, `forecast`,
   `comparison` or `general`.
4. The chosen route produces the answer. Prompts include today's date in
   Asia/Kolkata and the list of active stores with their cities.
5. Save the exchange only if it succeeded, then return the response.

## Routes

- **sales** — get similar examples from Pinecone, generate SQL, check it, run
  it, turn the rows into an answer
- **forecast** — same steps as sales, but reads `sales_forecast`
- **comparison** — the LLM extracts the metric, store and two date ranges as
  structured data. Fixed, parameterised SQL gets both values. Python
  calculates the change.
- **general** — the LLM answers directly, with no database access

## SQL safety: every generated query passes all layers

1. Parse the SQL and allow exactly one SELECT statement
2. Allow only known tables, columns and functions
3. Add a row limit
4. Run as a read-only database user, with a query timeout

If a check or the query fails, send the error to the LLM and retry once. If it
fails again, return a clear error. A retried query goes through every layer
again.

## Offline jobs (run by command, not during a request)

- **seed** — creates stores and sales data
- **index examples** — embeds question/SQL examples and stores them in Pinecone
- **train forecasts** — trains one Prophet model per store, tests it on
  held-out data, and replaces that store's rows in `sales_forecast`
- **run evals** — runs the eval set and reports accuracy

## Folder structure

- `app/api/` — endpoints and request/response models, no business logic
- `app/services/` — one module per job: routing, follow-ups, text-to-SQL,
  forecast, comparison, answer writing
- `app/sql_safety/` — SQL checks only, no LLM calls
- `app/llm/` — the only place that creates chat or embedding models
- `app/retrieval/` — the only place that talks to Pinecone
- `app/db/` — connections, table definitions, queries
- `app/prompts/` — prompt text, kept apart from code
- `jobs/`, `evals/`, `tests/`

## Database tables

- **o_site** — `site_code` (PK), `site_name`, `city`, `is_active`
- **sales_txn** — `txn_id` (PK), `bill_no`, `amount` (whole rupees),
  `bill_time`, `store_code` (FK to `o_site.site_code`)
- **sales_forecast** — `site_code` (FK), `date`, `predicted`,
  `predicted_lower`, `predicted_upper`; primary key (`site_code`, `date`)
- **conversation_message** — `id` (PK), `session_id`, `question`,
  `standalone_question`, `answer`, `created_at`

## Database users

- **app user** — reads and writes; used by the app and offline jobs
- **read-only user** — SELECT on `o_site`, `sales_txn` and `sales_forecast`
  only; the only user that runs LLM-generated SQL. It cannot read
  conversations.

## Response shape

- Success: `answer`, `route`, `sql` (null when no generated SQL was used),
  `request_id`
- Error: `error_code`, `message`, `request_id`

## When something fails

- **Pinecone down** — use fixed examples and log a warning
- **LLM down or rate limited** — return 503 with a clear message
- **Postgres down** — return 503
- **SQL still invalid after the retry** — return 422 and ask the user to
  rephrase
- **No matching rows** — a normal answer saying no data was found

## Configuration

Chat provider, chat model, embedding model, keys, database URLs, timeout and
row limit come from environment variables. Changing the embedding model means
rebuilding the Pinecone index.
