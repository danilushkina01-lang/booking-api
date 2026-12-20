from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.auth_service import auth_service

router = APIRouter()


class TokenRequest(BaseModel):
    username: str
    password: str


@router.post("/auth/token")
async def issue_token(payload: TokenRequest, session: AsyncSession = Depends(get_session)):
    access_token = await auth_service.authenticate(session, payload.username, payload.password)
    return {"access_token": access_token, "token_type": "bearer"}
