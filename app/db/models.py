from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class OSite(Base):
    __tablename__ = "o_site"
    __table_args__ = (UniqueConstraint("site_name", name="uq_o_site_site_name"),)

    site_code: Mapped[str] = mapped_column(String(20), primary_key=True)
    site_name: Mapped[str] = mapped_column(String(100))
    city: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true())


class SalesTxn(Base):
    __tablename__ = "sales_txn"
    __table_args__ = (
        UniqueConstraint("bill_no", name="uq_sales_txn_bill_no"),
        CheckConstraint("amount > 0", name="ck_sales_txn_amount_positive"),
        Index("ix_sales_txn_store_code_bill_time", "store_code", "bill_time"),
        Index("ix_sales_txn_bill_time", "bill_time"),
    )

    txn_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    bill_no: Mapped[str] = mapped_column(String(50))
    amount: Mapped[int] = mapped_column(Integer)
    # India local time, stored without a time zone.
    bill_time: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    store_code: Mapped[str] = mapped_column(
        String(20), ForeignKey("o_site.site_code", name="fk_sales_txn_store_code")
    )
