import asyncio
import random
from datetime import date

import httpx

WORKDAY, HOLIDAY = "0", "1"
RETRYABLE = (httpx.TimeoutException, httpx.TransportError)


class CalendarService:
    def __init__(self, client: httpx.AsyncClient, base_url: str):
        self._client = client
        self._base_url = base_url
        self._cache: dict[date, bool] = {}  # True = рабочий день

    async def ensure_working_day(self, day: date) -> None:
        try:
            is_workday = await self._fetch(day)
        except (RETRYABLE, httpx.HTTPStatusError):
            is_workday = day.weekday() < 5  # фолбэк: пн–пт рабочие
            self.stale = True
        self._cache[day] = is_workday

    async def _fetch(self, day: date) -> bool:
        url = f"{self._base_url}/{day.strftime('%Y%m%d')}"
        for attempt in range(4):
            try:
                resp = await self._client.get(url, timeout=httpx.Timeout(connect=2.0, read=5.0))
                resp.raise_for_status()
                if resp.text == "100":
                    raise InvalidDateError()
                return resp.text == WORKDAY
            except RETRYABLE as e:
                if attempt == 3:
                    raise
            except httpx.HTTPStatusError as e:
                if e.response.status_code < 500:
                    raise  # 4xx — не ретраим
                if attempt == 3:
                    raise
            await asyncio.sleep(0.5 * 2**attempt + random.uniform(0, 0.3))
