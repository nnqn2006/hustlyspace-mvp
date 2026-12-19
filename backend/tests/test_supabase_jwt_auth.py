from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

from app.api.deps import current_user
from app.core.config import settings


class FakeSigningKey:
    def __init__(self, key):
        self.key = key


class FakeJwksClient:
    def __init__(self, key):
        self.key = key

    def get_signing_key_from_jwt(self, token):
        return FakeSigningKey(self.key)


def make_token(private_key, *, audience="authenticated", role="authenticated", subject="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"):
    issuer = "https://example-project.supabase.co/auth/v1"
    now = datetime.now(timezone.utc)
    claims = {
        "iss": issuer,
        "aud": audience,
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=5)).timestamp()),
    }
    return jwt.encode(claims, private_key, algorithm="RS256", headers={"kid": "unit-test-key"})


def test_supabase_jwt_verifies_signature_issuer_audience_and_user_id(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()
    monkeypatch.setattr(settings, "supabase_url", "https://example-project.supabase.co")
    monkeypatch.setattr(current_user, "_jwks_client", lambda _url: FakeJwksClient(public_key))

    token = make_token(private_key)
    assert current_user._verify_supabase_access_token(token) == UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


def test_supabase_jwt_rejects_wrong_role(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(settings, "supabase_url", "https://example-project.supabase.co")
    monkeypatch.setattr(current_user, "_jwks_client", lambda _url: FakeJwksClient(private_key.public_key()))

    token = make_token(private_key, role="anon")
    with pytest.raises(HTTPException) as error:
        current_user._verify_supabase_access_token(token)
    assert error.value.status_code == 401


def test_supabase_jwt_rejects_wrong_audience(monkeypatch):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(settings, "supabase_url", "https://example-project.supabase.co")
    monkeypatch.setattr(current_user, "_jwks_client", lambda _url: FakeJwksClient(private_key.public_key()))

    token = make_token(private_key, audience="anon")
    with pytest.raises(HTTPException) as error:
        current_user._verify_supabase_access_token(token)
    assert error.value.status_code == 401


def test_legacy_hs256_token_is_verified_by_supabase_auth_endpoint(monkeypatch):
    import httpx

    user_id = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
    monkeypatch.setattr(settings, "supabase_url", "https://example-project.supabase.co")
    monkeypatch.setattr(settings, "supabase_publishable_key", "sb_publishable_test")
    calls = {}

    class FakeResponse:
        status_code = 200
        def raise_for_status(self):
            return None
        def json(self):
            return {"id": user_id}

    def fake_get(url, *, headers, timeout):
        calls.update(url=url, headers=headers, timeout=timeout)
        return FakeResponse()

    monkeypatch.setattr(current_user.httpx, "get", fake_get)
    token = jwt.encode({"sub": user_id, "role": "authenticated"}, "test-secret-that-is-at-least-thirty-two-bytes-long", algorithm="HS256")
    assert current_user._verify_supabase_access_token(token) == UUID(user_id)
    assert calls["url"] == "https://example-project.supabase.co/auth/v1/user"
    assert calls["headers"]["apikey"] == "sb_publishable_test"
    assert calls["headers"]["Authorization"] == f"Bearer {token}"
