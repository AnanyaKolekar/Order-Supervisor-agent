from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://order_supervisor:order_supervisor@localhost:5432/order_supervisor"
    temporal_server: str = "localhost:7233"
    temporal_namespace: str = "default"
    groq_api_key: str = ""
    model_name: str = "llama-3.3-70b-versatile"
    log_level: str = "INFO"
    task_queue: str = "order-supervisor-queue"


settings = Settings()
