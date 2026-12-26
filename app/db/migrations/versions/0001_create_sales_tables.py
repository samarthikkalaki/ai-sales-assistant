"""Create o_site and sales_txn.

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "o_site",
        sa.Column("site_code", sa.String(20), primary_key=True),
        sa.Column("site_name", sa.String(100), nullable=False),
        sa.Column("city", sa.String(100), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("site_name", name="uq_o_site_site_name"),
    )
    op.create_table(
        "sales_txn",
        sa.Column("txn_id", sa.BigInteger, sa.Identity(always=True), primary_key=True),
        sa.Column("bill_no", sa.String(50), nullable=False),
        sa.Column("amount", sa.Integer, nullable=False),
        sa.Column("bill_time", sa.DateTime(timezone=False), nullable=False),
        sa.Column("store_code", sa.String(20), nullable=False),
        sa.ForeignKeyConstraint(
            ["store_code"], ["o_site.site_code"], name="fk_sales_txn_store_code"
        ),
        sa.UniqueConstraint("bill_no", name="uq_sales_txn_bill_no"),
        sa.CheckConstraint("amount > 0", name="ck_sales_txn_amount_positive"),
    )
    op.create_index(
        "ix_sales_txn_store_code_bill_time", "sales_txn", ["store_code", "bill_time"]
    )
    op.create_index("ix_sales_txn_bill_time", "sales_txn", ["bill_time"])


def downgrade() -> None:
    op.drop_table("sales_txn")
    op.drop_table("o_site")
