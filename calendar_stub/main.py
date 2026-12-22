"""
Заглушка производственного календаря.

Повторяет контракт isdayoff.ru: GET /{YYYYMMDD} возвращает "0" (рабочий день),
"1" (выходной) или "100" (некорректная дата). Рабочими считаются понедельник —
пятница, так что поведение предсказуемо и тесты не зависят от календаря на год.

Дополнительно у заглушки есть управляющий эндпоинт, которым приёмочные тесты
переключают её в режим отказа и медленного ответа. Ваш сервис про этот
эндпоинт знать не должен: для него заглушка — обычный внешний API.

Запуск:
    uvicorn stub_calendar.main:app --port 9000
"""

from __future__ import annotations

import asyncio
import datetime as dt
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response

from pydantic import BaseModel, Field
from fastapi.responses import PlainTextResponse

app = FastAPI()

# режим: ok — обычная работа, fail — соединение не проходит, slow — ответ через 30 секунд
_mode = "ok"


class ModeRequest(BaseModel):
    mode: str


def _parse(day: str) -> dt.date:
    if len(day) != 8 or not day.isdigit():
        raise ValueError(day)
    return dt.date(int(day[:4]), int(day[4:6]), int(day[6:]))


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/control/mode")
async def get_mode() -> dict:
    return {"mode": _mode}


@app.post("/control/mode")
async def set_mode(payload: ModeRequest) -> dict:
    global _mode
    if payload.mode not in ("ok", "fail", "slow"):
        raise HTTPException(status_code=422, detail="unknown mode")
    _mode = payload.mode
    return {"mode": _mode}


@app.get("/{day}", response_class=PlainTextResponse)
async def working_day(day: str) -> str:
    try:
        parsed = _parse(day)
    except ValueError:
        return "100"

    if _mode == "fail":
        raise HTTPException(status_code=503, detail="calendar unavailable")
    if _mode == "slow":
        await asyncio.sleep(30)

    # 5 (суббота) и 6 (воскресенье) — выходные
    return "1" if parsed.weekday() >= 5 else "0"