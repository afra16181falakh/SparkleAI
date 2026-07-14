from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ENVIRONMENT: str = "local"
    DEBUG: bool = True
    PROJECT_NAME: str = "SparkleAI Try-On Platform"
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://sparkleai:sparkleai@localhost:5432/sparkleai"
    DATABASE_ECHO: bool = False

    # Auth
    SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Object storage (S3 / R2 / MinIO compatible)
    S3_ENDPOINT_URL: str | None = None
    S3_REGION: str = "us-east-1"
    S3_ACCESS_KEY_ID: str = "minioadmin"
    S3_SECRET_ACCESS_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "sparkleai-assets"
    S3_USE_SSL: bool = True
    S3_PUBLIC_BASE_URL: str | None = None
    PRESIGNED_URL_EXPIRE_SECONDS: int = 300
    MAX_UPLOAD_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB

    # Public storefront tenant resolution: if the request Host header ends
    # with ".{STOREFRONT_BASE_DOMAIN}", the leading label is treated as the
    # tenant slug (e.g. "acme.tryon.example.com" -> "acme"). Left unset for
    # local dev, where slug resolution falls back to the X-Tenant-Slug
    # header or ?brand= query param instead.
    STOREFRONT_BASE_DOMAIN: str | None = None

    # CORS
    CORS_ORIGINS: list[str] = ["*"]

    # Logging
    LOG_LEVEL: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
