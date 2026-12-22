from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator


class BookingStatusOut(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"

class BookingCreateRequest(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)

    starts_at: datetime
    ends_at: datetime
    resource_id: str
    comment: str | None = None



    @field_validator("starts_at")
    @classmethod
    def starts_at_aligned_to_quarter(cls, v: datetime) -> datetime:
        if v.minute % 15 != 0 or v.second != 0 or v.microsecond != 0:
            raise ValueError("starts_at должен быть выровнен по 15 минутам")
        return v

    @model_validator(mode="after")
    def check_interval(self) -> "BookingCreateRequest":
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at должна быть позже starts_at")
        duration = self.ends_at - self.starts_at
        if duration > timedelta(hours=8):
            raise ValueError("максимальная длительность брони — 8 часов")
        if duration.total_seconds() % (15 * 60) != 0:
            raise ValueError("длительность должна быть кратна 15 минутам")
        return self


class Pagination(BaseModel):
    total: int
    limit: int
    offset: int
    has_more: bool


from pydantic import BaseModel, ConfigDict

class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    resource_id: UUID
    user_id: UUID
    starts_at: datetime
    ends_at: datetime
    comment: str | None = None
    status: BookingStatusOut
    calendar_data_stale: bool = False



class BookingListResponse(BaseModel):
    data: list[BookingResponse]
    pagination: Pagination
