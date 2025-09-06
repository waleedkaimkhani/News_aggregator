from typing import List

from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    url: str = "postgresql://postgres:postgres@db:5432/newsdb"
    echo: bool = False
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30


class MLSettings(BaseSettings):
    MODEL_SERVICE_URL: str = "http://model_service:8001"
    embedding_model_name: str = "all-MiniLM-L6-v2"
    category_model_name: str = "bart-large-mnli"
    CATEGORIZE_BATCH_SIZE: int = 2
    CATEGORIZE_TIMEOUT: int = 720
    similarity_threshold: float = 0.85
    categories: List[str] = [
        "Politics",
        "Business",
        "Technology",
        "Sports",
        "Entertainment",
        "World",
        "Health",
        "Science",
    ]


class PrefectSettings(BaseSettings):
    PREFECT_WORK_DIRECTORY: str = "/app/backend"

    class Config:
        extra = "ignore"


class AppSettings(BaseSettings):
    environment: str = "development"
    debug: bool = False
    database: DatabaseSettings
    ml: MLSettings
    prefect: PrefectSettings
    refresh_interval: int = 300
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"

    class Config:
        env_nested_delimiter = "__"
        env_file = ".env"  # Relative path from backend/config to project root
        env_file_encoding = "utf-8"
