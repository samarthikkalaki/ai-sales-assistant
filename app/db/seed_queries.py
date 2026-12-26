from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import batched

from sqlalchemy import Engine, delete, func, insert, select
from sqlalchemy.dialects.postgresql import insert as postgres_insert

from app.db.models import OSite, SalesTxn

BATCH_SIZE = 5_000


@dataclass(frozen=True)
class StoreTotal:
    store_code: str
    rows: int
    amount: int
    first_bill: datetime
    last_bill: datetime


def replace_sales(
    engine: Engine,
    stores: Sequence[dict[str, object]],
    bills: Iterable[dict[str, object]],
    batch_size: int = BATCH_SIZE,
) -> list[StoreTotal]:
    """Update the stores and replace every bill, all in one transaction."""
    upsert = postgres_insert(OSite).values(list(stores))
    upsert = upsert.on_conflict_do_update(
        index_elements=[OSite.site_code],
        set_={
            name: upsert.excluded[name]
            for name in ("site_name", "city", "is_active")
        },
    )
    totals = (
        select(
            SalesTxn.store_code,
            func.count(),
            func.sum(SalesTxn.amount),
            func.min(SalesTxn.bill_time),
            func.max(SalesTxn.bill_time),
        )
        .group_by(SalesTxn.store_code)
        .order_by(SalesTxn.store_code)
    )
    with engine.begin() as connection:
        connection.execute(upsert)
        connection.execute(delete(SalesTxn))
        for batch in batched(bills, batch_size):
            connection.execute(insert(SalesTxn), list(batch))
        return [StoreTotal(*row) for row in connection.execute(totals)]
