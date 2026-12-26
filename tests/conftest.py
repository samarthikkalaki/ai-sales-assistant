import os
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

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
