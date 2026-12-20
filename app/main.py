from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.schemas.errors import ApiError, error_payload
from app.routers import auth, booking, health, resources

app = FastAPI(title="Booking API")

# ---- роутеры ----
app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(booking.router, prefix="/api/v1")
app.include_router(resources.router, prefix="/api/v1")

# ---- обработчики ошибок ----


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError):
    return JSONResponse(status_code=exc.status_code,
                        content=error_payload(exc.code, exc.message, exc.details))


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    details = []
    for e in exc.errors():
        loc = ".".join(str(p) for p in e.get("loc", []) if p != "body")
        details.append({"field": loc or "body", "issue": e.get("type", "invalid"),
                        "message": e.get("msg", "")})
    return JSONResponse(status_code=422,
                        content=error_payload("VALIDATION_ERROR", "Ошибка валидации запроса", details))


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    codes = {401: "UNAUTHORIZED", 403: "FORBIDDEN", 404: "NOT_FOUND", 409: "CONFLICT"}
    return JSONResponse(status_code=exc.status_code,
                        content=error_payload(codes.get(exc.status_code, "HTTP_ERROR"), str(exc.detail)))


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500,
                        content=error_payload("INTERNAL_ERROR", "Внутренняя ошибка сервера"))
