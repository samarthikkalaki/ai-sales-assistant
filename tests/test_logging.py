import io
import json
import logging
import re
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import DatabaseUnavailableError
from app.logging import REQUEST_LOGGER, JsonFormatter
from app.main import create_app
from app.settings import Settings
from tests.test_health import UNREACHABLE_URL


@pytest.fixture
def log_output() -> Iterator[io.StringIO]:
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger(REQUEST_LOGGER)
    logger.addHandler(handler)
    yield output
    logger.removeHandler(handler)


def test_one_json_line_per_request(client: TestClient, log_output: io.StringIO) -> None:
    response = client.get("/health")

    lines = log_output.getvalue().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["request_id"] == response.headers["X-Request-ID"]
    assert entry["method"] == "GET"
    assert entry["path"] == "/health"
    assert entry["status"] == 200
    assert entry["duration_ms"] >= 0


def test_unexpected_error_is_logged_on_the_same_line(
    app: FastAPI, client: TestClient, log_output: io.StringIO
) -> None:
    @app.get("/boom")
    def boom() -> None:
        try:
            try:
                raise KeyError("context detail")
            except KeyError:
                raise ValueError("cause detail")  # noqa: B904
        except ValueError as error:
            raise RuntimeError("internal detail") from error

    client.get("/boom")

    lines = log_output.getvalue().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["status"] == 500
    types = [item["type"] for item in entry["error"]]
    assert types == ["RuntimeError", "ValueError", "KeyError"]
    for item in entry["error"]:
        assert any(re.search(r"test_logging\.py:\d+$", place) for place in item["at"])
    assert "detail" not in lines[0]


def test_each_request_gets_its_own_id(client: TestClient) -> None:
    first = client.get("/health", headers={"X-Request-ID": "from-client"})
    second = client.get("/health")

    assert first.headers["X-Request-ID"] != "from-client"
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_known_error_cause_is_logged_without_secrets(
    log_output: io.StringIO,
) -> None:
    app = create_app(Settings(database_url=UNREACHABLE_URL))
    with TestClient(app) as client:
        response = client.get("/health")

    line = log_output.getvalue().strip()
    entry = json.loads(line)
    assert entry["error_code"] == "database_unavailable"
    assert entry["reason"] == "OperationalError: connection refused"
    assert "secret" not in line
    assert "postgresql" not in line
    assert set(response.json()) == {"error_code", "message", "request_id"}


def test_reason_never_copies_the_cause_message(
    app: FastAPI, client: TestClient, log_output: io.StringIO
) -> None:
    @app.get("/caused")
    def caused() -> None:
        try:
            raise RuntimeError(UNREACHABLE_URL)
        except RuntimeError as error:
            raise DatabaseUnavailableError() from error

    client.get("/caused")

    line = log_output.getvalue().strip()
    assert json.loads(line)["reason"] == "RuntimeError"
    assert "secret" not in line
    assert "postgresql" not in line
