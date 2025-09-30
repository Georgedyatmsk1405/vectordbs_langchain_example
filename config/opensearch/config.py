"""Application configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    HOST: str = "localhost"
    PORT: int = 9200
    ADMIN_USER: str = "admin"
    ADMIN_PASSWORD: str = "StrongPassword123!"


opensearch_settings = Settings()
