from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.security import get_current_user
from app.db.models import Role
from app.db.session import get_session
from app.schemas.errors import ApiError
from app.schemas.resources import ResourceResponse
from app.repositories.resource_repo import resource_repo
import datetime as dt
from app.services.booking_service import booking_service


router = APIRouter()


class ResourceCreateRequest(BaseModel):
    name: str
    capacity: int
    is_active: bool = True


@router.post("/resources", status_code=201, response_model=ResourceResponse)
async def create_resource(
    payload: ResourceCreateRequest,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    if user.role != Role.admin:
        raise ApiError(403, "FORBIDDEN", "Создавать ресурсы может только администратор")
    resource = await resource_repo.create(
        session, name=payload.name, capacity=payload.capacity,
        is_active=payload.is_active,
    )
    await session.commit()
    return ResourceResponse.model_validate(resource)

@router.get("/resources/{resource_id}/availability")
async def get_availability(
    resource_id: UUID,
    date: dt.date,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    slots = await booking_service.availability(session, resource_id, date)
    return {"date": date.isoformat(), "slots": slots}
