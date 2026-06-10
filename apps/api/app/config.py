"""12-factor configuration (OF-S1-1).

Settings load from environment variables (and an optional .env). The defaults
target a local sqlite file so the API boots with zero infrastructure for quick
tests; docker-compose overrides them to point at Postgres/Redis/MinIO.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    environment: str = "development"

    # Async driver powers the app; the sync URL is used by Alembic only.
    database_url: str = "sqlite+aiosqlite:///./openfelt.db"
    sync_database_url: str = "sqlite:///./openfelt.db"

    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "openfelt"
    s3_secret_key: str = "openfelt-secret"
    s3_bucket: str = "openfelt-uploads"

    # Session / CSRF.
    session_secret: str = "dev-only-change-me"
    session_cookie_name: str = "openfelt_session"
    session_ttl_seconds: int = 60 * 60 * 24 * 14  # 14 days
    csrf_header_name: str = "x-csrf-token"

    web_origin: str = "http://localhost:5173"

    # Layers with more features than this are served as MVT tiles (ADR-003).
    tiling_threshold: int = 5000

    # Optional OAuth provider.
    github_client_id: str | None = None
    github_client_secret: str | None = None

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def cookie_secure(self) -> bool:
        # Browsers reject Secure cookies over plain http://localhost in dev.
        return self.is_production


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
