import json
import logging
import sys
import time
import traceback
from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import Request, Response

from app.errors import AppError, error_response

REQUEST_LOGGER = "app.request"

logger = logging.getLogger(REQUEST_LOGGER)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(getattr(record, "fields", {"message": record.getMessage()}))


def configure_logging() -> None:
    """Send request logs to stdout as JSON, replacing Uvicorn's access log."""
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logging.getLogger("uvicorn.access").disabled = True


def describe_error(error: BaseException) -> list[dict[str, object]]:
    """List each exception in the chain by type and location.

    Messages and source lines are left out: they may hold secrets.
    """
    chain: list[dict[str, object]] = []
    seen: set[int] = set()
    current: BaseException | None = error
    while current and id(current) not in seen:
        seen.add(id(current))
        frames = traceback.extract_tb(current.__traceback__)
        chain.append(
            {
                "type": type(current).__name__,
                "at": [f"{frame.filename}:{frame.lineno}" for frame in frames],
            }
        )
        context = None if current.__suppress_context__ else current.__context__
        current = current.__cause__ or context
    return chain


async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Give each request an ID and write one log line for it."""
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = time.perf_counter()
    failure: list[dict[str, object]] = []
    try:
        response = await call_next(request)
    except Exception as error:
        failure = describe_error(error)
        response = error_response(
            request_id, AppError.status_code, AppError.error_code, AppError.message
        )
    response.headers["X-Request-ID"] = request_id
    fields = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
    }
    for name in ("error_code", "reason"):
        if value := getattr(request.state, name, None):
            fields[name] = value
    if failure:
        fields["error"] = failure
    logger.info("request", extra={"fields": fields})
    return response
