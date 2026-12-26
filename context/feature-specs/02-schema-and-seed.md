# Feature Spec 02 — Schema and Seed Data

## Goal

Create the store and sales tables, and fill them with realistic, repeatable
sales data.

## Scope

- New dependency: alembic
- SQLAlchemy models and one Alembic migration for `o_site` and `sales_txn`
- Seed command: `python -m jobs.seed`
- Tests, and the new commands added to `CLAUDE.md`

## Out of scope

- `sales_forecast` and `conversation_message`; the specs that use them add
  them
- The read-only database user (spec 03)
- Any API endpoint

## Tables

**o_site**

- `site_code` varchar(20), primary key
- `site_name` varchar(100), required, unique
- `city` varchar(100), required
- `is_active` boolean, required, default true

**sales_txn**

- `txn_id` bigint, auto-generated primary key
- `bill_no` varchar(50), required, unique
- `amount` integer, whole rupees, required, greater than 0
- `bill_time` timestamp without time zone, required, in India local time
- `store_code`, required, foreign key to `o_site.site_code`
- Indexes on (`store_code`, `bill_time`) and on `bill_time`

## Stores

| Code | Name          | City      | Typical weekday bills |
| ---- | ------------- | --------- | --------------------- |
| E101 | Koregaon Park | Pune      | 45                    |
| E102 | Hinjewadi     | Pune      | 30                    |
| E103 | Bandra        | Mumbai    | 55                    |
| E104 | Jubilee Hills | Hyderabad | 35                    |

## Sales patterns

- Saturday and Sunday: about 40% more bills
- The 14 days before Diwali: about 80% more bills
- Diwali dates: 2024-11-01, 2025-10-20, 2026-11-08, 2027-10-29
- Growth: about 10% a year, except E102, which falls about 5% a year.
  Measured from the fixed date 2024-01-01.
- E103 in June 2026: about 35% fewer bills (store renovation)
- Small random variation from day to day
- Bill amounts from 300 to 15,000 rupees; most are between 1,000 and 3,000
- Bill times between 11:00 and 21:00
- Bill number format: `E101-20261225-0001`

## Seed rules

- Creates 2 years of data ending yesterday in Asia/Kolkata. `--end-date`
  can set a different last day.
- One store's sales for one day depend only on a fixed seed, the store and the
  date. Running the job tomorrow must not change older days.
- Runs in one transaction: update or create the stores, then replace all rows
  in `sales_txn`. If it fails, the old data stays.
- Inserts in bulk and finishes in under 60 seconds
- Prints rows and total sales per store, and the first and last date
- Stops with a clear error if the date range needs a missing Diwali date

## Migrations

- Alembic reads the database URL from the app settings
- `alembic upgrade head` creates the tables; `alembic downgrade base` removes
  them
- Tests run migrations on the test database only

## Tests

- Migration works in both directions
- The database rejects a zero amount, an unknown store and a repeated bill
  number
- Seeding the same date range twice gives identical sales
- Moving the end date by one day does not change the days both ranges share
- Weekend, Diwali and June 2026 patterns are visible in the data
- A failed seed keeps the old data
- Tests use short date ranges where possible, to stay fast

## Acceptance criteria

- [ ] `alembic upgrade head` works on an empty database
- [ ] The seed creates 4 stores and 2 years of sales, ending yesterday
- [ ] A SQL query shows E103's sales for May, June and July 2026, with a clear
      drop in June
- [ ] Two runs give the same row count and total sales per store
- [ ] Ruff and pytest pass locally and in CI
- [ ] The progress tracker is updated
