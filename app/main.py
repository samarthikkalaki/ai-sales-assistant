from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health
from app.db.connection import create_db_engine
from app.errors import register_error_handlers
from app.logging import configure_logging, log_requests
from app.settings import Settings, load_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    app.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    configure_logging()
    app = FastAPI(title="AI Sales Assistant", lifespan=lifespan)
    app.state.engine = create_db_engine(settings.database_url)
    app.middleware("http")(log_requests)
    register_error_handlers(app)
    app.include_router(health.router)
    return app


app = create_app()
