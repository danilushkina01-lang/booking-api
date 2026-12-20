from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    field: str
    issue: str
    message: str


class ApiError(Exception):
    """Доменная ошибка. Обработчик в main.py превращает её в контрактное тело."""

    def __init__(self, status_code: int, code: str, message: str,
                 details: list[dict[str, Any]] | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details or []


def error_payload(code: str, message: str,
                  details: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or [],
            "request_id": str(uuid.uuid4()),
        }
    }
