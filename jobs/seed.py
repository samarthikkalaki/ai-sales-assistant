"""Fill the database with dummy sales: `python -m jobs.seed`."""

import argparse
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime

from sqlalchemy import Engine
from sqlalchemy.exc import ProgrammingError, SQLAlchemyError

from app.db.connection import create_db_engine
from app.db.seed_queries import replace_sales
from app.errors import SettingsError, describe_cause
from app.settings import load_settings
from jobs.sales_generator import (
    SeedError,
    check_diwali_date,
    date_range,
    generate_sales,
    yesterday_in_india,
)
from jobs.seed_data import STORE_ROWS


def run(engine: Engine, start: date, end: date) -> str:
    """Replace the sales data and return a summary."""
    totals = replace_sales(engine, STORE_ROWS, generate_sales(start, end))
    lines = [
        f"{total.store_code}: {total.rows} rows, total {total.amount} rupees"
        for total in totals
    ]
    lines.append(f"First date: {min(t.first_bill for t in totals).date()}")
    lines.append(f"Last date: {max(t.last_bill for t in totals).date()}")
    return "\n".join(lines)


def parse_arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m jobs.seed")
    parser.add_argument(
        "--end-date",
        type=date.fromisoformat,
        help="last day of data, YYYY-MM-DD (default: yesterday in India)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = parse_arguments(argv)
    end = arguments.end_date or yesterday_in_india(datetime.now(UTC))
    try:
        # Checked first, so an unsupported year is reported before date arithmetic.
        check_diwali_date(end.year)
        start, end = date_range(end)
        engine = create_db_engine(load_settings().database_url)
        try:
            print(run(engine, start, end))
        finally:
            engine.dispose()
    except (SeedError, SettingsError) as error:
        print(f"Seed failed: {error}", file=sys.stderr)
        return 1
    except ProgrammingError:
        print(
            "Seed failed: the tables are missing or out of date. "
            "Run `alembic upgrade head`.",
            file=sys.stderr,
        )
        return 1
    except SQLAlchemyError as error:
        print(f"Seed failed: {describe_cause(error)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
