"""Application configuration."""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    OPENAPI_KEY: str = str(os.getenv("OPENAPI_KEY"))


settings = Settings()
