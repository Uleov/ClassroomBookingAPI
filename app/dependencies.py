from fastapi import Header, Query, Depends
from app.config import get_settings, Settings

def get_request_id(x_request_id: str = Header(..., alias="X-Request-Id")) -> str:
    return x_request_id

def get_pagination(
    limit: int = Query(None, ge=1, le=100),
    offset: int = Query(0, ge=0),
    settings: Settings = Depends(get_settings)
):
    if limit is None:
        limit = settings.default_limit
    return {"limit": limit, "offset": offset}
