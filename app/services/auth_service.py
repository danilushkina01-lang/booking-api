from __future__ import annotations

import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import User
from app.schemas.errors import ApiError

_jwt_secret = getattr(settings, "jwt_secret", "dev-secret-change-me")
_jwt_alg = getattr(settings, "jwt_algorithm", "HS256")
_jwt_ttl_minutes = getattr(settings, "jwt_ttl_minutes", 60)

PBKDF2_ITERATIONS = 100_000


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


class AuthService:
    async def authenticate(self, session: AsyncSession, username: str,
                           password: str) -> str:
        from app.repositories.user_repo import user_repo

        user = await user_repo.get_by_login(session, username)
        if user is None or not verify_password(password, user.password_hash):
            raise ApiError(401, "UNAUTHORIZED", "Неверный логин или пароль")

        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user.id),
            "role": user.role.value,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=_jwt_ttl_minutes)).timestamp()),
        }
        return jwt.encode(payload, _jwt_secret, algorithm=_jwt_alg)


auth_service = AuthService()
