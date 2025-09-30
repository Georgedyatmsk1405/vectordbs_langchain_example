"""Application configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    HOST: str = "localhost"
    PORT: int = 6333


qdrant_settings = Settings()
