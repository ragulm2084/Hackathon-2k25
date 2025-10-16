from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Security
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 8 * 60

    # Database
    DATABASE_URL: str | None = os.environ.get("DATABASE_URL")

    # Admin seed
    ADMIN_EMAIL: str = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    ADMIN_PASSWORD: str = os.environ.get("ADMIN_PASSWORD", "admin123")
    ADMIN_NAME: str = os.environ.get("ADMIN_NAME", "Administrator")

    # Detection
    DETECTION_BACKEND: str = os.environ.get("DETECTION_BACKEND", "mock")  # mock | ultralytics
    YOLO_MODEL_PATH: str | None = os.environ.get("YOLO_MODEL_PATH")

    # Paths
    SNAPSHOT_DIR: str = os.environ.get("SNAPSHOT_DIR", "/workspace/backend/data/snapshots")

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    # SMTP (optional)
    SMTP_HOST: str | None = os.environ.get("SMTP_HOST")
    SMTP_PORT: int | None = int(os.environ.get("SMTP_PORT", "0") or 0)
    SMTP_USER: str | None = os.environ.get("SMTP_USER")
    SMTP_PASSWORD: str | None = os.environ.get("SMTP_PASSWORD")
    SMTP_FROM: str | None = os.environ.get("SMTP_FROM")

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
