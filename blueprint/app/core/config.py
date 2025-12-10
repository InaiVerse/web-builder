import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import List


_CONFIG_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _CONFIG_DIR.parent.parent
_PROJECT_ROOT = _BACKEND_DIR.parent

_ENV_CANDIDATES = [
    _PROJECT_ROOT / ".env",
    _BACKEND_DIR / ".env",
]

for env_candidate in _ENV_CANDIDATES:
    if env_candidate.exists():
        _ENV_FILE = env_candidate
        break
else:
    _ENV_FILE = _ENV_CANDIDATES[0]


class Settings(BaseSettings):
    groq_api_key: str
    cors_origins: str = "http://localhost:2025,http://127.0.0.1:2025,http://localhost:5173,http://127.0.0.1:5173,http://192.168.1.166:2025"
    rate_limit_per_minute: int = 30
    max_file_size: int = 10485760  # 10MB
    environment: str = "development"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = _ENV_FILE
        extra = "ignore"  # Allow extra fields in .env without validation errors

settings = Settings()
