from functools import lru_cache
from uuid import UUID

import httpx
import jwt
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientError

from app.core.config import settings

_bearer = HTTPBearer(auto_error=False, scheme_name="SupabaseBearer")


@lru_cache(maxsize=4)
def _jwks_client(jwks_url: str) -> PyJWKClient:
    # Supabase's JWKS edge cache is 10 minutes. Keep our cache no longer than that.
    return PyJWKClient(jwks_url, cache_jwk_set=True, lifespan=600, timeout=5)


def _verify_supabase_access_token(token: str) -> UUID:
    if not settings.supabase_url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase authentication is not configured on this API.",
        )

    issuer = f"{settings.supabase_url.rstrip('/')}/auth/v1"
    try:
        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")
        if algorithm in {"ES256", "RS256"}:
            # Asymmetric signing keys are verified locally against Supabase's cached JWKS.
            jwks_url = f"{issuer}/.well-known/jwks.json"
            signing_key = _jwks_client(jwks_url).get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["ES256", "RS256"],
                audience="authenticated",
                issuer=issuer,
                options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            )
            if claims.get("role") != "authenticated":
                raise InvalidTokenError("JWT role is not authenticated")
            return UUID(str(claims["sub"]))

        if algorithm == "HS256":
            # Supabase's legacy symmetric JWT secret has no public JWKS key.
            # Ask the Auth server to validate the token instead of storing that secret here.
            if not settings.supabase_publishable_key:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="SUPABASE_PUBLISHABLE_KEY is required for legacy HS256 token verification.",
                )
            response = httpx.get(
                f"{issuer}/user",
                headers={
                    "apikey": settings.supabase_publishable_key,
                    "Authorization": f"Bearer {token}",
                },
                timeout=5.0,
            )
            if response.status_code in (401, 403):
                raise InvalidTokenError("Supabase Auth rejected the access token")
            response.raise_for_status()
            user = response.json()
            return UUID(str(user["id"]))

        raise InvalidTokenError("Unsupported Supabase JWT signing algorithm")
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase Auth could not be reached to validate the access token.",
        ) from exc
    except (InvalidTokenError, PyJWKClientError, KeyError, ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Supabase access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    x_dev_user_id: UUID | None = Header(default=None, alias="X-Dev-User-ID"),
) -> UUID:
    """Resolve the authenticated Supabase subject. Dev identity is local-only."""
    if credentials is not None:
        return _verify_supabase_access_token(credentials.credentials)

    if settings.app_env.lower() == "development" and x_dev_user_id is not None:
        return x_dev_user_id

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing Bearer access token. Sign in to Hustlyspace first.",
        headers={"WWW-Authenticate": "Bearer"},
    )
