from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Uses .env file for local development.
    """
    
    # Database
    database_url: str = "postgresql://user:password@localhost/fit1_db"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = True
    
    # CORS - allows frontend to communicate with backend
    frontend_url: str = "http://localhost:8081"
    frontend_url_prod: str = "https://yourdomain.com"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    """
    Returns cached settings instance.
    This ensures we only load environment variables once.
    """
    return Settings()
