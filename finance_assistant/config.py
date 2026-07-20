"""
Application configuration using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Telegram
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    
    # Gmail API
    gmail_client_id: str = ""
    gmail_client_secret: str = ""
    gmail_refresh_token: str = ""
    
    # Database
    database_url: str = "sqlite:///finance.db"
    
    # OCR
    tesseract_path: str = "/usr/bin/tesseract"
    paddleocr_lang: str = "en"
    
    # Dashboard
    dashboard_host: str = "0.0.0.0"
    dashboard_port: int = 8080
    dashboard_secret: str = ""
    
    # Hermes
    hermes_profile: str = "default"
    
    # LLM for categorization/planning
    llm_model: str = "anthropic/claude-sonnet-4"
    llm_provider: str = "openrouter"
    openrouter_api_key: str = ""
    
    # Security
    secret_key: str = "change-me-in-production"
    rate_limit_per_minute: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()