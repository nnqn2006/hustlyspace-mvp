from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import settings
from app.db.session import get_engine
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Liveness + database connectivity check for local development/deploy."""
    if not settings.database_url:
        return HealthResponse(
            status="ok",
            service="api",
            database="not_configured",
            environment=settings.app_env,
        )

    with get_engine().connect() as connection:
        connection.execute(text("SELECT 1"))

    return HealthResponse(
        status="ok",
        service="api",
        database="connected",
        environment=settings.app_env,
    )
