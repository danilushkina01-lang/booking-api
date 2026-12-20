from __future__ import annotations

from uuid import UUID

import jwt
from fastapi import Depends, Header
from jwt import PyJWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import User
from app.db.session import get_session
from app.repositories.user_repo import user_repo
from app.schemas.errors import ApiError

_jwt_secret = getattr(settings, "jwt_secret", "dev-secret-change-me")
_jwt_alg = getattr(settings, "jwt_algorithm", "HS256")


async def get_current_user(
    authorization: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise ApiError(401, "UNAUTHORIZED", "Требуется Bearer-токен")

    token = authorization.removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, _jwt_secret, algorithms=[_jwt_alg])
    except PyJWTError:
        raise ApiError(401, "UNAUTHORIZED", "Невалидный токен")

    try:
        user_id = UUID(str(payload["sub"]))
    except (KeyError, ValueError):
        raise ApiError(401, "UNAUTHORIZED", "Невалидный токен")

    user = await user_repo.get_by_id(session, user_id)
    if user is None:
        raise ApiError(401, "UNAUTHORIZED", "Пользователь не найден")
    return user
