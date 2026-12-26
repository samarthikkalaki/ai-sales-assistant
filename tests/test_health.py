from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings

UNREACHABLE_URL = "postgresql+psycopg://user:secret@127.0.0.1:1/sales_assistant_test"


@pytest.fixture
def offline_client() -> Iterator[TestClient]:
    app = create_app(Settings(database_url=UNREACHABLE_URL))
    with TestClient(app) as client:
        yield client


def test_health_returns_200_with_a_real_database(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_returns_503_when_database_is_unreachable(
    offline_client: TestClient,
) -> None:
    response = offline_client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["error_code"] == "database_unavailable"
    assert body["message"]
    assert body["request_id"] == response.headers["X-Request-ID"]
    assert "secret" not in response.text


def test_app_starts_when_database_is_down(offline_client: TestClient) -> None:
    assert offline_client.get("/openapi.json").status_code == 200
