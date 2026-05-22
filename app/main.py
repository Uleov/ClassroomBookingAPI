import asyncio
from fastapi import FastAPI, Depends
from app.config import get_settings, Settings
from app.routers import rooms, bookings

app = FastAPI(title=get_settings().app_name)

app.include_router(rooms.router)
app.include_router(bookings.router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/config")
def read_config(settings: Settings = Depends(get_settings)):
    return {
        "app_name": settings.app_name,
        "default_limit": settings.default_limit,
        "external_calendar_url": settings.external_calendar_url
    }

@app.get("/external-calendar/status")
async def external_calendar_status(settings: Settings = Depends(get_settings)):
    await asyncio.sleep(0.1)
    return {
        "available": True,
        "source": settings.external_calendar_url
    }
