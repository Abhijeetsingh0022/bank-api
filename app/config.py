"""
App-wide settings loaded from environment variables (or .env file).
Pydantic's BaseSettings auto-reads from ENV and .env.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./bank.db"
    APP_TITLE: str = "Bank Branch API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# Single shared instance - import this everywhere
settings = Settings()
