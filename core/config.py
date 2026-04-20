from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # App
    APP_NAME: str = "Nutrition Calculator API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change_me"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:1722004@localhost:5432/nutrition_db"
    DATABASE_URL_SYNC: str = "postgresql://postgres:1722004@localhost:5432/nutrition_db"

    # LLM
    OPENAI_API_KEY: str = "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"
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8080"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
