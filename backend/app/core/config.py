"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "JobFlow"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me"
    api_v1_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    allowed_origins: str = "http://localhost:3000"
    encryption_key: str = "change-me-32-byte-fernet-compatible-key!!"

    database_url: str = "postgresql+asyncpg://jobflow:jobflow_dev_password@localhost:5432/jobflow"
    database_url_sync: str = "postgresql://jobflow:jobflow_dev_password@localhost:5432/jobflow"

    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"
    gmail_redirect_uri: str = "http://localhost:8000/api/v1/gmail/callback"

    # WorkOS SSO (preferred for Google login / enterprise IdP)
    workos_api_key: str = ""
    workos_client_id: str = ""
    workos_redirect_uri: str = "http://localhost:8000/api/v1/auth/workos/callback"
    workos_organization_id: str = ""  # optional; e.g. org_test_idp for staging tests

    github_client_id: str = ""
    github_client_secret: str = ""
    github_redirect_uri: str = "http://localhost:8000/api/v1/auth/github/callback"

    # Ollama Cloud — users paste keys in Settings; env key is optional shared fallback
    ollama_cloud_api_url: str = "https://ollama.com/api"
    ollama_cloud_api_key: str = ""
    ollama_default_model: str = "llama3.1"

    storage_backend: str = "local"
    storage_local_path: str = "./storage/uploads"
    s3_endpoint_url: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_bucket_name: str = "jobflow"
    s3_region: str = "us-east-1"

    rate_limit_per_minute: int = 120
    email_sync_interval_minutes: int = 15

    max_upload_size_mb: int = 10
    allowed_resume_extensions: List[str] = Field(default_factory=lambda: [".pdf", ".docx"])

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_origins(cls, value: str | List[str]) -> str:
        if isinstance(value, list):
            return ",".join(value)
        return value

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
