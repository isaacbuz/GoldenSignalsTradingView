"""Application configuration using Pydantic Settings."""
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "GoldenSignals TradingView UI API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Demo Mode
    DEMO_MODE: bool = True  # Set to False to use real data sources

    # API Configuration
    API_BASE_URL: str = "http://localhost:8000"
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # LLM Configuration
    LLM_PROVIDER: Literal["stub", "openai", "xai", "anthropic"] = "stub"
    LLM_API_KEY: str | None = None
    LLM_MODEL: str = "gpt-4"  # Used when provider is openai/xai/anthropic

    # Database (for future production mode)
    DATABASE_URL: str | None = None
    REDIS_URL: str | None = None

    # Market Data Provider (for future production mode)
    MARKET_DATA_PROVIDER: Literal["demo", "alpaca", "finnhub", "polygon"] = "demo"
    MARKET_DATA_API_KEY: str | None = None

    # WebSocket Configuration
    WS_ENABLED: bool = True
    WS_UPDATE_INTERVAL_SECONDS: float = 2.0  # How often to push updates in demo mode


# Global settings instance
settings = Settings()

