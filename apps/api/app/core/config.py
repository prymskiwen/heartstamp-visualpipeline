from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Visual Pipeline API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: List[str] = ["*"]
    
    # Artifact Limits
    MAX_PAYLOAD_SIZE_BYTES: int = 10 * 1024 * 1024 # 10MB
    SUPPORTED_MIME_TYPES: set[str] = {"image/jpeg", "image/png", "application/pdf"}
    
    # Database
    DATABASE_URL: str = "postgresql://heartstamp:password123@db:5432/heartstamp"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

settings = Settings()