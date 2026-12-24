import pytest
import jwt

from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
)


def test_create_access_token():
    token = create_access_token(
        user_id="user-123",
        tenant_id="tenant-456",
    )

    assert isinstance(token, str)


def test_decode_access_token():
    token = create_access_token(
        user_id="user-123",
        tenant_id="tenant-456",
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "user-123"
    assert payload["tenant_id"] == "tenant-456"


def test_invalid_token_is_rejected():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.token.value")


def test_expired_token_is_rejected():
    expired_payload = {
        "sub": "user-123",
        "tenant_id": "tenant-456",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
    }

    expired_token = jwt.encode(
        expired_payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired_token)