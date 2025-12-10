from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    GROQ_API_KEY: str = Field(..., env="GROQ_API_KEY")
    MODEL_NAME: str = Field("llama-3.3-70b-versatile", env="MODEL_NAME")
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        extra = 'ignore'


settings = Settings()
