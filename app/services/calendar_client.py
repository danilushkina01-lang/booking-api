from __future__ import annotations

import datetime as dt

import httpx

from app.core.config import settings

_TIMEOUT = 2.0  # slow-режим заглушки держит 30 с — должны отвалиться раньше


class CalendarClient:
    def __init__(self, base_url: str = settings.calendar_base_url):
        self._client = httpx.AsyncClient(base_url=base_url, timeout=_TIMEOUT)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def is_working_day(self, day: dt.date) -> bool | None:
        """True — рабочий, False — выходной, None — календарь недоступен."""
        try:
            response = await self._client.get(f"/{day.strftime('%Y%m%d')}")
            response.raise_for_status()
            text = response.text.strip()
            return text == "0" if text in ("0", "1") else None
        except (httpx.TimeoutException, httpx.RequestError, httpx.HTTPStatusError):
            return None
