from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query

from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.bookings import (
    BookingCreateRequest,
    BookingListResponse,
    BookingResponse,
    BookingStatusOut,
    Pagination,
)
from app.services.booking_service import booking_service

router = APIRouter()


@router.post("/bookings", status_code=201)
async def create_booking(
    payload: BookingCreateRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    booking = await booking_service.create(session, user, payload, idempotency_key)
    await session.commit()
    await session.refresh(booking)
    body = BookingResponse.model_validate(booking).model_dump(mode="json")
    return JSONResponse(
        status_code=201,
        headers={"Location": f"/bookings/{booking.id}"},
        content=body,
    )


@router.get("/bookings", response_model=BookingListResponse)
async def list_bookings(
    resource_id: UUID | None = None,
    status: BookingStatusOut | None = None,
    limit: int = Query(default=20, ge=1),
    offset: int = Query(default=0, ge=0),
    sort: str | None = None,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    limit = min(limit, 100)  # капим, а не отклоняем
    items, total = await booking_service.list_bookings(
        session, user, resource_id=resource_id, status=status,
        limit=limit, offset=offset, sort=sort,
    )
    return BookingListResponse(
        data=[BookingResponse.model_validate(b) for b in items],
        pagination=Pagination(
            total=total, limit=limit, offset=offset,
            has_more=offset + len(items) < total,
        ),
    )


@router.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        booking_uuid = UUID(booking_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="NOT_FOUND")
    booking = await booking_service.get(session, user, booking_uuid)
    return BookingResponse.model_validate(booking)

@router.post("/bookings/{booking_id}/confirm", response_model=BookingResponse)
async def confirm_booking(
    booking_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    booking = await booking_service.confirm(session, user, booking_id)
    await session.commit()
    await session.refresh(booking)
    return BookingResponse.model_validate(booking)

@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    booking_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    booking = await booking_service.cancel(session, user, booking_id)
    await session.commit()
    await session.refresh(booking)
    return BookingResponse.model_validate(booking)
