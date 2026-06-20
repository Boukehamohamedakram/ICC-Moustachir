import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://moustachir:moustachir_pwd@db:5432/moustachir_dwh")
    SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "supersecretkey_moustachir_analytics_2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    RAW_STORAGE_DIR: str = os.getenv("RAW_STORAGE_DIR", "/app/raw")
    # Development toggle to disable authentication checks when True
    DISABLE_AUTH: bool = os.getenv("DISABLE_AUTH", "False").lower() == "true"
    
    class Config:
        env_file = ".env"

settings = Settings()
