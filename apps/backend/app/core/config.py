
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Resolve the OpsPilot repository root.
PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    APP_NAME: str = "OpsPilot"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str = (
        "postgresql+psycopg://opspilot:opspilot@localhost:5432/opspilot"
    )

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
