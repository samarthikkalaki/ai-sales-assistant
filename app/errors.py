from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

HTTP_ERROR_CODES = {404: "not_found", 405: "method_not_allowed"}
# Text to look for in a cause, and the fixed reason to log for it.
KNOWN_REASONS = {
    "connection refused": "connection refused",
    "timeout expired": "connection timed out",
    "password authentication failed": "password authentication failed",
    "failed to resolve host": "host not found",
    "does not exist": "database or user does not exist",
}


class SettingsError(Exception):
    """A required setting is missing or wrong, so the app cannot start."""


class AppError(Exception):
    """A known error that is safe to show to the user."""

    status_code = 500
    error_code = "internal_error"
    message = "Something went wrong."


class DatabaseUnavailableError(AppError):
    status_code = 503
    error_code = "database_unavailable"
    message = "The database is not reachable."


def error_response(
    request_id: str,
    status_code: int,
    error_code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        {"error_code": error_code, "message": message, "request_id": request_id},
        status_code=status_code,
        headers=headers,
    )


def describe_cause(cause: BaseException) -> str:
    """Summarise a cause for the log without copying any of its message.

    The message may hold a password or connection string.
    """
    name = type(cause).__name__
    message = str(cause).lower()
    for text, reason in KNOWN_REASONS.items():
        if text in message:
            return f"{name}: {reason}"
    return name


def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    request.state.error_code = error.error_code
    if error.__cause__:
        request.state.reason = describe_cause(error.__cause__)
    return error_response(
        request.state.request_id, error.status_code, error.error_code, error.message
    )


def handle_validation_error(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    fields = ", ".join(
        ".".join(str(part) for part in item["loc"]) for item in error.errors()
    )
    return error_response(
        request.state.request_id, 422, "validation_error", f"Invalid input: {fields}"
    )


def handle_http_error(request: Request, error: HTTPException) -> JSONResponse:
    return error_response(
        request.state.request_id,
        error.status_code,
        HTTP_ERROR_CODES.get(error.status_code, "http_error"),
        str(error.detail),
        error.headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    """Handle known errors. Unexpected ones are handled by the request middleware."""
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(HTTPException, handle_http_error)
