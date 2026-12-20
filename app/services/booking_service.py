from __future__ import annotations
from datetime import datetime, date, timezone, timedelta


from uuid import UUID

import hashlib
import json

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Booking, BookingStatus, IdempotencyKey, Resource
from app.schemas.bookings import BookingCreateRequest
from app.schemas.errors import ApiError
from app.services.calendar_client import CalendarClient

SORTABLE_FIELDS = {"created_at", "starts_at", "ends_at", "status"}


class BookingService:
    async def create(self, session: AsyncSession, user, payload: BookingCreateRequest,
                     idempotency_key: str) -> Booking:
        request_hash = self._hash(payload)

        existing = await session.get(IdempotencyKey, (user.id, idempotency_key))
        if existing is not None:
            if existing.request_hash != request_hash:
                raise ApiError(409, "IDEMPOTENCY_MISMATCH",
                               "Ключ уже использован с другим телом запроса")
            if existing.booking_id is not None:
                return await session.get(Booking, existing.booking_id)
            raise ApiError(409, "BOOKING_CREATION_IN_PROGRESS",
                           "Предыдущий запрос с этим ключом ещё обрабатывается")

        try:
            rid = UUID(str(payload.resource_id))
        except ValueError:
            raise ApiError(404, "NOT_FOUND", "Ресурс не найден")

        resource = await session.get(Resource, rid)
        if resource is None:
            raise ApiError(404, "NOT_FOUND", "Ресурс не найден")

        if not resource.is_active:
            raise ApiError(409, "RESOURCE_INACTIVE", "Ресурс неактивен")

        if payload.starts_at <= datetime.now(payload.starts_at.tzinfo):
            raise ApiError(422, "VALIDATION_ERROR", "Время начала должно быть в будущем")

        max_active = getattr(settings, "max_active_bookings", 10)
        active = await session.scalar(
            select(func.count()).select_from(Booking).where(
                Booking.user_id == user.id,
                Booking.status.in_([BookingStatus.pending, BookingStatus.confirmed]),
            )
        )
        if active >= max_active:
            raise ApiError(409, "BOOKING_LIMIT_REACHED",
                           f"Превышен лимит активных броней ({max_active})")

        if await self._has_overlap(session, payload):
            raise ApiError(409, "SLOT_TAKEN", "Слот уже занят")
        cal = CalendarClient()
        try:
            working_day = await cal.is_working_day(payload.starts_at.date())
        finally:
            await cal.aclose()

        if working_day is False:
            raise ApiError(422, "NON_WORKING_DAY", "Бронировать можно только на рабочие дни")

        booking = Booking(
            resource_id=rid,
            user_id=user.id,
            starts_at=payload.starts_at,
            ends_at=payload.ends_at,
            status=BookingStatus.pending,
            calendar_data_stale=(working_day is None),
        )

        session.add(booking)
        try:
            await session.flush()
        except IntegrityError:
            await session.rollback()
            raise ApiError(409, "SLOT_TAKEN", "Слот уже занят")

        session.add(IdempotencyKey(
            user_id=user.id, key=idempotency_key,
            request_hash=request_hash, booking_id=booking.id,
        ))
        return booking

    async def list_bookings(self, session, user, *, resource_id=None, status=None,
                            limit=20, offset=0, sort=None):
        conditions = []
        if user.role.value != "admin":
            conditions.append(Booking.user_id == user.id)
        if resource_id is not None:
            conditions.append(Booking.resource_id == resource_id)
        if status is not None:
            conditions.append(Booking.status == BookingStatus(status.value))

        order = []
        if sort:
            field = sort.lstrip("-")
            if field not in SORTABLE_FIELDS:
                raise ApiError(400, "INVALID_SORT", f"Сортировка по полю {sort!r} недоступна",
                               [{"field": "sort", "issue": "unknown_field",
                                 "message": "Доступные поля: " + ", ".join(sorted(SORTABLE_FIELDS))}])
            col = getattr(Booking, field)
            order = [col.desc() if sort.startswith("-") else col.asc()]
        if not order:
            order = [Booking.created_at.desc()]

        base = select(Booking).where(*conditions)
        total = await session.scalar(select(func.count()).select_from(base.subquery()))
        stmt = base.order_by(*order).limit(limit).offset(offset)
        items = (await session.execute(stmt)).scalars().all()
        return list(items), int(total or 0)

    async def get(self, session, user, booking_id):
        booking = await session.get(Booking, booking_id)
        if booking is None or (booking.user_id != user.id and user.role.value != "admin"):
            raise ApiError(404, "NOT_FOUND", "Бронь не найдена")
        return booking
    async def confirm(self, session: AsyncSession, user, booking_id):
        booking = await session.get(Booking, booking_id)
        if booking is None:
            raise ApiError(404, "NOT_FOUND", "Бронь не найдена")
        if booking.user_id != user.id and user.role.value != "admin":
            raise ApiError(403, "FORBIDDEN", "Подтвердить можно только свою бронь")
        if booking.status != BookingStatus.pending:
            raise ApiError(409, "CONFLICT",
                           f"Бронь в статусе {booking.status.value} не может быть подтверждена")
        booking.status = BookingStatus.confirmed
        return booking

    async def availability(self, session, resource_id, day):
        if await session.get(Resource, resource_id) is None:
            raise ApiError(404, "NOT_FOUND", "Ресурс не найден")
        day_start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        booked = (await session.execute(
            select(Booking).where(
                Booking.resource_id == resource_id,
                Booking.status != BookingStatus.cancelled,
                Booking.starts_at < day_end,
                Booking.ends_at > day_start,
            )
        )).scalars().all()

        slots, cursor = [], day_start
        while cursor + timedelta(minutes=15) <= day_end:
            interval = (cursor, cursor + timedelta(minutes=15))
            if not any(b.starts_at < interval[1] and b.ends_at > interval[0] for b in booked):
                slots.append({"starts_at": cursor, "ends_at": interval[1]})
            cursor = interval[1]
        return slots

    async def cancel(self, session, user, booking_id):
        booking = await session.get(Booking, booking_id)
        if booking is None:
            raise ApiError(404, "NOT_FOUND", "Бронь не найдена")
        if booking.user_id != user.id and user.role.value != "admin":
            raise ApiError(403, "FORBIDDEN", "Отменить можно только свою бронь")
        if booking.status == BookingStatus.cancelled:
            raise ApiError(409, "ALREADY_CANCELLED", "Бронь уже отменена")
        booking.status = BookingStatus.cancelled
        return booking


    def _hash(self, payload) -> str:
        data = json.dumps(
            {"resource_id": str(payload.resource_id),
             "starts_at": payload.starts_at.isoformat(),
             "ends_at": payload.ends_at.isoformat()},
            sort_keys=True,
        )
        return hashlib.sha256(data.encode()).hexdigest()

    async def _has_overlap(self, session, payload) -> bool:
        stmt = select(Booking.id).where(
            Booking.resource_id == payload.resource_id,
            Booking.status != BookingStatus.cancelled,
            Booking.starts_at < payload.ends_at,
            Booking.ends_at > payload.starts_at,
        )
        return (await session.execute(stmt)).first() is not None
    

booking_service = BookingService()
