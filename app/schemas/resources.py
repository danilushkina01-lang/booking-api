from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class ResourceResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    name: str
    capacity: int
    is_active: bool
