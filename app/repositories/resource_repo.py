from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Resource


class ResourceRepository:
    async def get(self, session: AsyncSession, resource_id) -> Resource | None:
        return await session.get(Resource, resource_id)

    async def create(self, session: AsyncSession, *, name: str,
                     capacity: int, is_active: bool = True) -> Resource:
        resource = Resource(name=name, capacity=capacity, is_active=is_active)
        session.add(resource)
        await session.flush()
        return resource


resource_repo = ResourceRepository()
