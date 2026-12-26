import os
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, text

from app.db.connection import create_db_engine
from tests.database_guard import require_test_database


class TestDatabaseSettings(BaseSettings):
    __test__ = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    test_database_url: str


def pytest_configure(config: pytest.Config) -> None:
    """Point the app at the test database before any test imports it."""
    try:
        url = require_test_database(TestDatabaseSettings().test_database_url)
    except ValidationError:
        pytest.exit("TEST_DATABASE_URL is not set", returncode=1)
    except ValueError as error:
        pytest.exit(str(error), returncode=1)
    os.environ["DATABASE_URL"] = url


@pytest.fixture
def app() -> FastAPI:
    from app.main import create_app

    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    require_test_database(os.environ["DATABASE_URL"])
    return Config("alembic.ini")


@pytest.fixture(scope="session")
def migrated_database(alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")


@pytest.fixture
def db_engine(migrated_database: None) -> Iterator[Engine]:
    """An engine on the test database, with the sales tables empty."""
    engine = create_db_engine(require_test_database(os.environ["DATABASE_URL"]))
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE sales_txn, o_site"))
    yield engine
    engine.dispose()
