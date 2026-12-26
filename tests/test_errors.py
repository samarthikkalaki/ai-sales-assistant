import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import AppError


class SampleError(AppError):
    status_code = 409
    error_code = "sample_error"
    message = "A sample problem."


@pytest.fixture(autouse=True)
def failing_routes(app: FastAPI) -> None:
    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("internal detail")

    @app.get("/known")
    def known() -> None:
        raise SampleError()

    @app.get("/number/{value}")
    def number(value: int) -> int:
        return value


def assert_error(client: TestClient, path: str, status: int, code: str) -> str:
    response = client.get(path)

    assert response.status_code == status
    body = response.json()
    assert set(body) == {"error_code", "message", "request_id"}
    assert body["error_code"] == code
    assert body["request_id"] == response.headers["X-Request-ID"]
    return response.text


def test_unexpected_error_hides_internal_details(client: TestClient) -> None:
    text = assert_error(client, "/boom", 500, "internal_error")

    assert "internal detail" not in text
    assert "RuntimeError" not in text


def test_known_error_uses_the_standard_shape(client: TestClient) -> None:
    assert_error(client, "/known", 409, "sample_error")


def test_validation_error_uses_the_standard_shape(client: TestClient) -> None:
    assert_error(client, "/number/abc", 422, "validation_error")


def test_unknown_path_uses_the_standard_shape(client: TestClient) -> None:
    assert_error(client, "/missing", 404, "not_found")


def test_wrong_method_uses_the_standard_shape(client: TestClient) -> None:
    response = client.post("/health")

    assert response.status_code == 405
    assert response.json()["error_code"] == "method_not_allowed"
    assert response.headers["Allow"] == "GET"
