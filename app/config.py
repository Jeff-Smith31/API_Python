import os
from functools import lru_cache
from typing import List

from pydantic import AnyUrl, BaseSettings, Field, validator


class Settings(BaseSettings):
    app_name: str = "API_Python Sample"
    environment: str = Field("development", env="ENVIRONMENT")

    # Security settings
    jwt_secret_key: str = Field("CHANGE_ME_DEV_SECRET", env="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # CORS
    cors_allowed_origins: List[str] = Field(default_factory=lambda: ["*"])

    # Database (default to local SQLite)
    database_url: str = Field("sqlite:///./data.db", env="DATABASE_URL")

    class Config:
        env_file = ".env"
        case_sensitive = False

    @validator("cors_allowed_origins", pre=True)
    def parse_cors(cls, v):
        if isinstance(v, str):
            # Allow comma separated lists in env var
            return [s.strip() for s in v.split(",") if s.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
