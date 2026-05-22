from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Classroom Booking API"
    default_limit: int = 10
    external_calendar_url: str = "http://external-calendar.local"

    model_config = SettingsConfigDict(env_prefix="COURSE_")

@lru_cache
def get_settings() -> Settings:
    return Settings()
