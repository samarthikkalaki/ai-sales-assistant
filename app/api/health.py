from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.db.connection import check_database

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    database: str


@router.get("/health")
def health(request: Request) -> HealthResponse:
    check_database(request.app.state.engine)
    return HealthResponse(status="ok", database="ok")
