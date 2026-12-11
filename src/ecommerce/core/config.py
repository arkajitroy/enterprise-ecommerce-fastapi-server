"""Application configuration loaded via pydantic-settings."""

from __future__ import annotations

from enum import StrEnum
from functools import lru_cache

from pydantic import BaseModel, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_JWT_SECRETS: frozenset[str] = frozenset(
    {
        "",
        "changeme",
        "secret",
        "dev-insecure-jwt-secret-change-me-32chars",
    }
)


class AppEnv(StrEnum):
    """Deployment environment."""

    DEVELOPMENT = "development"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class OutboxRelayMode(StrEnum):
    """Outbox event dispatch strategy."""

    INLINE = "inline"
    WORKER = "worker"


class LogFormat(StrEnum):
    """Structured log output format."""

    JSON = "json"
    CONSOLE = "console"


class AppSettings(BaseModel):
    """Application identity and runtime mode."""

    name: str
    env: AppEnv
    debug: bool


class ApiSettings(BaseModel):
    """HTTP API routing, CORS, and OpenAPI docs settings."""

    v1_prefix: str
    cors_allowed_origins: list[str]
    docs_enabled: bool


class SecuritySettings(BaseModel):
    """Authentication and brute-force protection settings."""

    jwt_secret: str
    jwt_issuer: str
    jwt_audience: str
    access_token_ttl_minutes: int
    refresh_token_ttl_days: int
    login_max_failures: int
    login_lockout_minutes: int


class DatabaseSettings(BaseModel):
    """Async PostgreSQL connection and pool settings."""

    url: str
    pool_size: int
    max_overflow: int
    pool_timeout: int


class RedisSettings(BaseModel):
    """Redis and rate-limiting settings."""

    url: str
    rate_limit_enabled: bool


class StorageSettings(BaseModel):
    """S3-compatible object storage settings."""

    endpoint: str
    bucket: str
    access_key: str
    secret_key: str
    region: str


class EmailSettings(BaseModel):
    """SMTP email delivery settings."""

    host: str
    port: int
    username: str
    password: str
    from_address: str
    tls: bool


class PaymentsSettings(BaseModel):
    """Payment gateway settings."""

    provider: str
    razorpay_key_id: str
    razorpay_key_secret: str
    razorpay_webhook_secret: str


class ObservabilitySettings(BaseModel):
    """Logging and outbox observability settings."""

    log_level: str
    log_format: LogFormat
    outbox_relay_mode: OutboxRelayMode
    outbox_max_attempts: int


class Settings(BaseSettings):
    """Root settings model with flat env keys and grouped sub-model views."""

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.test"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "Ecommerce API"
    app_env: AppEnv = AppEnv.DEVELOPMENT
    debug: bool = False

    # API
    api_v1_prefix: str = "/api/v1"
    cors_allowed_origins: str = "http://localhost:3000"
    docs_enabled: bool = True

    # Observability / Outbox
    log_level: str = "INFO"
    log_format: LogFormat = LogFormat.JSON
    outbox_relay_mode: OutboxRelayMode = OutboxRelayMode.INLINE
    outbox_max_attempts: int = Field(default=10, ge=1)

    # Database
    database_url: str = "postgresql+asyncpg://ecommerce:ecommerce@localhost:5432/ecommerce"
    db_pool_size: int = Field(default=10, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_timeout: int = Field(default=30, ge=1)

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    rate_limit_enabled: bool = True

    # Security
    jwt_secret: str = "dev-insecure-jwt-secret-change-me-32chars"  # noqa: S105
    jwt_issuer: str = "ecommerce"
    jwt_audience: str = "ecommerce"
    access_token_ttl_minutes: int = Field(default=15, ge=1)
    refresh_token_ttl_days: int = Field(default=30, ge=1)
    login_max_failures: int = Field(default=5, ge=1)
    login_lockout_minutes: int = Field(default=15, ge=1)

    # Storage
    storage_endpoint: str = "http://localhost:9000"
    storage_bucket: str = "media"
    storage_access_key: str = "minioadmin"
    storage_secret_key: str = "minioadmin"  # noqa: S105
    storage_region: str = "us-east-1"

    # Email
    smtp_host: str = "localhost"
    smtp_port: int = Field(default=1025, ge=1, le=65535)
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = "no-reply@ecommerce.local"
    smtp_tls: bool = False

    # Payments
    payment_provider: str = "fake"
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    @model_validator(mode="after")
    def _validate_production_safety(self) -> Settings:
        if self.app_env != AppEnv.PRODUCTION:
            return self

        if self.debug:
            raise ValueError("DEBUG must be false in production.")
        if self.docs_enabled:
            raise ValueError("DOCS_ENABLED must be false in production.")
        if (
            self.jwt_secret in _INSECURE_JWT_SECRETS
            or self.jwt_secret.startswith("dev-")
            or len(self.jwt_secret) < 32
        ):
            raise ValueError("JWT_SECRET must be a strong >=32-char secret in production.")
        if self.storage_secret_key == "minioadmin":  # noqa: S105
            raise ValueError("STORAGE_SECRET_KEY must not use the default minioadmin secret.")
        return self

    @property
    def parsed_cors_origins(self) -> list[str]:
        """Return trimmed non-empty CORS origins."""
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    @property
    def app(self) -> AppSettings:
        return AppSettings(name=self.app_name, env=self.app_env, debug=self.debug)

    @property
    def api(self) -> ApiSettings:
        return ApiSettings(
            v1_prefix=self.api_v1_prefix,
            cors_allowed_origins=self.parsed_cors_origins,
            docs_enabled=self.docs_enabled,
        )

    @property
    def security(self) -> SecuritySettings:
        return SecuritySettings(
            jwt_secret=self.jwt_secret,
            jwt_issuer=self.jwt_issuer,
            jwt_audience=self.jwt_audience,
            access_token_ttl_minutes=self.access_token_ttl_minutes,
            refresh_token_ttl_days=self.refresh_token_ttl_days,
            login_max_failures=self.login_max_failures,
            login_lockout_minutes=self.login_lockout_minutes,
        )

    @property
    def database(self) -> DatabaseSettings:
        return DatabaseSettings(
            url=self.database_url,
            pool_size=self.db_pool_size,
            max_overflow=self.db_max_overflow,
            pool_timeout=self.db_pool_timeout,
        )

    @property
    def redis(self) -> RedisSettings:
        return RedisSettings(url=self.redis_url, rate_limit_enabled=self.rate_limit_enabled)

    @property
    def storage(self) -> StorageSettings:
        return StorageSettings(
            endpoint=self.storage_endpoint,
            bucket=self.storage_bucket,
            access_key=self.storage_access_key,
            secret_key=self.storage_secret_key,
            region=self.storage_region,
        )

    @property
    def email(self) -> EmailSettings:
        return EmailSettings(
            host=self.smtp_host,
            port=self.smtp_port,
            username=self.smtp_username,
            password=self.smtp_password,
            from_address=self.smtp_from,
            tls=self.smtp_tls,
        )

    @property
    def payments(self) -> PaymentsSettings:
        return PaymentsSettings(
            provider=self.payment_provider,
            razorpay_key_id=self.razorpay_key_id,
            razorpay_key_secret=self.razorpay_key_secret,
            razorpay_webhook_secret=self.razorpay_webhook_secret,
        )

    @property
    def observability(self) -> ObservabilitySettings:
        return ObservabilitySettings(
            log_level=self.log_level,
            log_format=self.log_format,
            outbox_relay_mode=self.outbox_relay_mode,
            outbox_max_attempts=self.outbox_max_attempts,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
