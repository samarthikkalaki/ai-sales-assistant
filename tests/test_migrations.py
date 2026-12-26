from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect

from app.db.models import Base

TABLES = {"o_site", "sales_txn"}


def test_downgrade_removes_tables_and_upgrade_creates_them(
    alembic_config: Config, db_engine: Engine
) -> None:
    try:
        command.downgrade(alembic_config, "base")
        assert not TABLES & set(inspect(db_engine).get_table_names())
    finally:
        command.upgrade(alembic_config, "head")

    assert TABLES <= set(inspect(db_engine).get_table_names())


def test_models_match_the_migration(db_engine: Engine) -> None:
    with db_engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []
