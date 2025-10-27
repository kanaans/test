from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = Field(default="Vision-LLM SaaS")
    debug: bool = Field(default_factory=lambda: bool(int(os.getenv("DEBUG", "0"))))
    database_url: str = Field(default="sqlite:///./data/app.db")
    firebase_credentials: Optional[Path] = Field(default=None)
    firebase_project_id: Optional[str] = Field(default=None)
    rabbitmq_url: str = Field(default=os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq//"))
    yolo_model_name: str = Field(default=os.getenv("YOLO_MODEL", "yolov8n.pt"))
    bitnet_model_name: str = Field(default=os.getenv("BITNET_MODEL", "microsoft/BitNet-small"))
    bitnet_enabled: bool = Field(default_factory=lambda: bool(int(os.getenv("BITNET_ENABLED", "0"))))
    stub_mode: bool = Field(default_factory=lambda: bool(int(os.getenv("APP_STUB_MODE", "1"))))
    auth_audience: Optional[str] = Field(default=os.getenv("AUTH_AUDIENCE"))
    auth_issuer: Optional[str] = Field(default=os.getenv("AUTH_ISSUER"))

    class Config:
        env_prefix = "APP_"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
