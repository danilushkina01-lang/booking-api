from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+asyncpg://booking:booking@localhost:5432/booking"
    calendar_base_url: str = "http://localhost:9000"
    jwt_secret: str = "dev-secret-not-for-production"
    jwt_algorithm: str = "HS256"
    token_ttl_minutes: int = 60
    max_active_bookings: int = 5
    pending_ttl_minutes: int = 15


settings = Settings()
