"""Application configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    CONNECTION_STRING: str = "postgresql://postgres:password@localhost:5432/vector_db"


pgvector_settings = Settings()
