from alembic import context

from app.db.connection import create_db_engine
from app.db.models import Base
from app.settings import load_settings


def run_migrations() -> None:
    engine = create_db_engine(load_settings().database_url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations()
