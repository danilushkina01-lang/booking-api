from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


class UserRepository:
    async def get_by_id(self, session: AsyncSession, user_id: UUID) -> User | None:
        return await session.get(User, user_id)

    async def get_by_login(self, session: AsyncSession, login: str) -> User | None:
        result = await session.execute(select(User).where(User.login == login))
        return result.scalar_one_or_none()


user_repo = UserRepository()
