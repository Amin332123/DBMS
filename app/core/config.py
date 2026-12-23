from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    secret_key: str
    algorithm: str = "HS256"
    expire_minutes_access: int = Field(
        default=30,
        validation_alias="ACCESS_TOKEN_EXPIRE_MINUTES",
    )
    expire_minutes_refresh: int = Field(
        default=10080,
        validation_alias=AliasChoices(
            "REFRESH_TOKEN_EXPIRE_MINUTES",
            "REFRESH_TOKEN_EXPIRE_MINUTE",
        ),
    )
    database_url: str
    app_name: str = "Digital Banking Management System"


settings = Settings()
