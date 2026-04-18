"""
Application configuration and environment variables management.
"""
import os
from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Air Quality Alert System"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # IQAir API Configuration
    IQAIR_API_KEY: Optional[str] = None
    IQAIR_BASE_URL: str = "https://api.iqair.com"

    # Supabase Database Configuration (Deprecated in favor of SQLite)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    # CORS Settings
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://air-quality-system.vercel.app",
    ]

    # Monitoring locations (non-metropolitan regions)
    MONITORED_LOCATIONS: List[str] = [
        # TODO: Add specific location IDs for target regions
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Using lru_cache ensures settings are loaded once
    and reused throughout the application lifecycle.
    """
    return Settings()


# Global settings instance
settings = get_settings()
