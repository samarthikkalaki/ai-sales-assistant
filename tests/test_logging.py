import io
import json
import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.logging import REQUEST_LOGGER, JsonFormatter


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
        raise RuntimeError("internal detail")

    client.get("/boom")

    lines = log_output.getvalue().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["status"] == 500
    assert "internal detail" in entry["error"]


def test_each_request_gets_its_own_id(client: TestClient) -> None:
    first = client.get("/health", headers={"X-Request-ID": "from-client"})
    second = client.get("/health")

    assert first.headers["X-Request-ID"] != "from-client"
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]
