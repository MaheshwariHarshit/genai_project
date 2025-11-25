# FILE: src/app/core/config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_ENV: str = os.getenv("APP_ENV", "development")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "changeme_replace_with_secure_random")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/genai_db")
    DATA_FOLDER: str = os.getenv("DATA_FOLDER", "./data")
    HACKATHON_PDF: str = os.getenv("HACKATHON_PDF", "/mnt/data/Hackathon.pdf")
    XYZ_LLM_API_KEY: str = os.getenv("XYZ_LLM_API_KEY", "")
    XYZ_LLM_ENDPOINT: str = os.getenv("XYZ_LLM_ENDPOINT", "https://api.xyz.com/v1/generate")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "xyz-large")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "xyz-embed-1")
    USE_FAISS: bool = os.getenv("USE_FAISS", "false").lower() == "true"
    FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "./faiss.index")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    REFRESH_SCHEDULE_CRON: str = os.getenv("REFRESH_SCHEDULE_CRON", "0 2 * * *")

settings = Settings()
