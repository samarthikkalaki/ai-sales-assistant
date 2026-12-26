from datetime import datetime

import pytest
from sqlalchemy import Engine, insert, select
from sqlalchemy.exc import IntegrityError

from app.db.models import OSite, SalesTxn

BILL = {
    "bill_no": "T001-20260101-0001",
    "amount": 500,
    "bill_time": datetime(2026, 1, 1, 12, 0),
    "store_code": "T001",
}


@pytest.fixture
def engine_with_store(db_engine: Engine) -> Engine:
    with db_engine.begin() as connection:
        connection.execute(
            insert(OSite).values(site_code="T001", site_name="Test", city="Pune")
        )
    return db_engine


def add_bill(engine: Engine, **changes: object) -> None:
    with engine.begin() as connection:
        connection.execute(insert(SalesTxn).values(BILL | changes))


def test_store_is_active_by_default(engine_with_store: Engine) -> None:
    with engine_with_store.connect() as connection:
        assert connection.scalar(select(OSite.is_active)) is True


@pytest.mark.parametrize(
    ("changes", "constraint"),
    [
        ({"amount": 0}, "ck_sales_txn_amount_positive"),
        ({"store_code": "NOPE"}, "fk_sales_txn_store_code"),
    ],
)
def test_bad_bill_is_rejected(
    engine_with_store: Engine, changes: dict[str, object], constraint: str
) -> None:
    with pytest.raises(IntegrityError, match=constraint):
        add_bill(engine_with_store, **changes)


def test_repeated_bill_number_is_rejected(engine_with_store: Engine) -> None:
    add_bill(engine_with_store)
    with pytest.raises(IntegrityError, match="uq_sales_txn_bill_no"):
        add_bill(engine_with_store)
