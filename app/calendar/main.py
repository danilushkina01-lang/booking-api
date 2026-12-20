
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    await cleaner.start()      # твой PendingCleaner
    yield
    await cleaner.stop()

app = FastAPI(lifespan=lifespan)
@app.get("/health")
@app.get("/api/v1/health")
async def health():
    return {"status": "ok"}


@app.get("/working-days/{day}")
def working_day(day: str):
    # Заглушка: все дни рабочие, кроме воскресенья
    from datetime import date
    return {"date": day, "is_working": date.fromisoformat(day).weekday() != 6}
