from collections.abc import Sequence
from datetime import date

import pytest
from sqlalchemy import Engine, event, func, select
from sqlalchemy.exc import IntegrityError

from app.db.models import OSite, SalesTxn
from app.db.seed_queries import replace_sales
from jobs import seed
from jobs.sales_generator import generate_sales
from jobs.seed_data import STORE_ROWS

START, END = date(2025, 3, 1), date(2025, 3, 5)


def stored_bills(engine: Engine) -> list[tuple]:
    """Every bill, without the generated ID."""
    query = select(
        SalesTxn.bill_no, SalesTxn.amount, SalesTxn.bill_time, SalesTxn.store_code
    ).order_by(SalesTxn.bill_no)
    with engine.connect() as connection:
        return [tuple(row) for row in connection.execute(query)]


def shared_days(bills: Sequence[tuple], start: date, end: date) -> list[tuple]:
    return [bill for bill in bills if start <= bill[2].date() <= end]


def test_seed_creates_four_active_stores(db_engine: Engine) -> None:
    seed.run(db_engine, START, END)
    with db_engine.connect() as connection:
        query = select(func.count()).select_from(OSite).where(OSite.is_active)
        assert connection.scalar(query) == 4


def test_seeding_twice_gives_identical_sales(db_engine: Engine) -> None:
    first_summary = seed.run(db_engine, START, END)
    first = stored_bills(db_engine)
    second_summary = seed.run(db_engine, START, END)

    assert first
    assert stored_bills(db_engine) == first
    assert second_summary == first_summary


def test_moving_the_end_date_keeps_shared_days(db_engine: Engine) -> None:
    seed.run(db_engine, START, END)
    before = stored_bills(db_engine)
    seed.run(db_engine, date(2025, 3, 2), date(2025, 3, 6))
    after = stored_bills(db_engine)

    shared = (date(2025, 3, 2), END)
    assert shared_days(after, *shared) == shared_days(before, *shared)
    assert not shared_days(after, START, START)


def test_summary_lists_each_store_and_the_dates(db_engine: Engine) -> None:
    summary = seed.run(db_engine, START, END)
    bills = stored_bills(db_engine)

    for store in ("E101", "E102", "E103", "E104"):
        amounts = [amount for _, amount, _, code in bills if code == store]
        assert f"{store}: {len(amounts)} rows, total {sum(amounts)} rupees" in summary
    assert "First date: 2025-03-01" in summary
    assert "Last date: 2025-03-05" in summary


def test_failure_part_way_through_keeps_the_old_data(db_engine: Engine) -> None:
    seed.run(db_engine, START, END)
    old = stored_bills(db_engine)
    rows = list(generate_sales(date(2025, 4, 1), date(2025, 4, 1)))
    # Batches of 10: rows 0-19 go in, then the third batch repeats a bill number.
    rows[25] = rows[25] | {"bill_no": rows[0]["bill_no"]}
    renamed = [store | {"city": "Elsewhere"} for store in STORE_ROWS]
    done: list[str] = []

    def record(conn, cursor, statement, parameters, context, executemany) -> None:
        done.append(statement)

    event.listen(db_engine, "after_cursor_execute", record)
    with pytest.raises(IntegrityError, match="uq_sales_txn_bill_no"):
        replace_sales(db_engine, renamed, rows, batch_size=10)
    event.remove(db_engine, "after_cursor_execute", record)

    assert any(sql.startswith("DELETE FROM sales_txn") for sql in done)
    assert sum(sql.startswith("INSERT INTO sales_txn") for sql in done) == 2
    assert stored_bills(db_engine) == old
    with db_engine.connect() as connection:
        assert "Elsewhere" not in connection.scalars(select(OSite.city)).all()


@pytest.mark.parametrize("value", ["yesterday", "2026-13-01"])
def test_badly_formed_end_date_is_rejected(value: str) -> None:
    with pytest.raises(SystemExit) as raised:
        seed.main(["--end-date", value])
    assert raised.value.code == 2


def test_end_date_without_diwali_dates_gives_a_clear_error(
    db_engine: Engine, capsys: pytest.CaptureFixture[str]
) -> None:
    assert seed.main(["--end-date", "2028-01-01"]) == 1
    assert "No Diwali date" in capsys.readouterr().err
    assert stored_bills(db_engine) == []
