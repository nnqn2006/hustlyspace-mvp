from uuid import UUID

from fastapi import Header, HTTPException, status

from app.core.config import settings


def get_current_user_id(
    x_dev_user_id: UUID | None = Header(default=None, alias="X-Dev-User-ID"),
) -> UUID:
    """Local-only identity shim. Replace with Supabase JWT verification before deployment."""
    if settings.app_env.lower() != "development":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication provider is not configured for this environment.",
        )
    if x_dev_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Dev-User-ID. This header is for local development only.",
        )
    return x_dev_user_id
