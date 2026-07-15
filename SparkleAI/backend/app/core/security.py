import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from typing import Any

import jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import InvalidCredentialsError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def generate_api_key() -> tuple[str, str]:
    """Returns (raw_key, prefix). The raw key is shown to the caller exactly
    once at creation time; only its hash is ever persisted."""
    raw_key = f"sk_live_{secrets.token_urlsafe(32)}"
    return raw_key, raw_key[:12]


def _create_token(subject: uuid.UUID, token_type: TokenType, expires_delta: timedelta, extra_claims: dict[str, Any]) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type.value,
        "iat": now,
        "exp": now + expires_delta,
        **extra_claims,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: uuid.UUID, tenant_id: uuid.UUID | None, is_superuser: bool) -> str:
    return _create_token(
        user_id,
        TokenType.ACCESS,
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        {"tenant_id": str(tenant_id) if tenant_id else None, "is_superuser": is_superuser},
    )


def create_refresh_token(user_id: uuid.UUID, tenant_id: uuid.UUID | None) -> str:
    return _create_token(
        user_id,
        TokenType.REFRESH,
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        {"tenant_id": str(tenant_id) if tenant_id else None},
    )


def decode_token(token: str, expected_type: TokenType) -> dict[str, Any]:
    """Raises the shared InvalidCredentialsError (not a bespoke exception)
    so every caller — the tenant-context dependency, the refresh endpoint —
    gets a clean 401 through the one registered exception handler, instead
    of needing its own try/except to avoid a 500."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise InvalidCredentialsError(f"Invalid or expired token: {exc}") from exc

    if payload.get("type") != expected_type.value:
        raise InvalidCredentialsError(
            f"expected token type '{expected_type.value}', got '{payload.get('type')}'"
        )

    return payload
