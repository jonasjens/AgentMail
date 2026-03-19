"""Application configuration via environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_prefix": "PHARMAMIND_", "env_file": ".env"}

    # Application
    app_name: str = "PharmaMind"
    debug: bool = False
    api_prefix: str = "/api/v1"
    secret_key: str = "change-me-in-production"
    allowed_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Database
    database_url: str = "postgresql+asyncpg://pharmamind:pharmamind@localhost:5432/pharmamind"
    database_echo: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # S3 / MinIO
    s3_endpoint: str = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket: str = "pharmamind"

    # Auth
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"

    # AI Engine
    embedding_model: str = "all-MiniLM-L6-v2"
    llm_model: str = "claude-sonnet-4-6"

    # External APIs
    pubchem_base_url: str = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
    uniprot_base_url: str = "https://rest.uniprot.org"
    clinicaltrials_base_url: str = "https://clinicaltrials.gov/api/v2"


@lru_cache
def get_settings() -> Settings:
    return Settings()
