"""
Merged Application Configuration Settings
Combines Blueprint Generator and Project Builder configurations
"""
from pydantic_settings import BaseSettings
from typing import List
from pathlib import Path
import os


class Settings(BaseSettings):
    # Environment
    environment: str = "development"
    port: int = 2020
    
    # API Keys - Blueprint Generator (Groq)
    groq_api_key: str = ""
    
    # API Keys - Project Builder (OpenAI Compatible)
    api_key: str = ""  # For project builder LLM
    base_url: str = ""  # For project builder LLM
    model_name: str = "moonshotai/kimi-k2-instruct-0905"  # Default model
    
    # CORS
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://localhost:5174,http://127.0.0.1:5174"
    
    # Rate Limiting
    rate_limit_per_minute: int = 30
    
    # File Upload
    max_file_size: int = 52428800  # 50MB
    
    # Database
    database_url: str = "sqlite:///./app.db"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Directories
    base_dir: Path = Path(__file__).resolve().parent.parent
    projects_dir: Path = base_dir / "Users_Projects"
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields in .env without validation errors


settings = Settings()

# Ensure projects directory exists
settings.projects_dir.mkdir(exist_ok=True, parents=True)
