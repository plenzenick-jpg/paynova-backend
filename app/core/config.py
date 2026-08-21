from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ============================================================
    # APPLICATION
    # ============================================================

    app_name: str = "PayNova"

    app_version: str = "1.0.0"

    environment: str = Field(
        default="development",
        validation_alias="ENVIRONMENT",
    )

    debug: bool = Field(
        default=False,
        validation_alias="DEBUG",
    )

    # ============================================================
    # DATABASE
    # ============================================================

    database_url: str

    # ============================================================
    # SECURITY / JWT
    # ============================================================

    jwt_secret: str

    jwt_algorithm: str = "HS256"

    jwt_access_token_expire_minutes: int = 60

    # ============================================================
    # OWNER ACCOUNT
    # ============================================================

    owner_email: str
    owner_password: str

    owner_first_name: str = "Brian"
    owner_last_name: str = "Buchi"

    # ============================================================
    # CORS
    # ============================================================

    frontend_url: str = "http://localhost:3000"

    cors_origins: str = (
        "http://localhost:3000,"
        "https://paynova-app.vercel.app"
    )

    # ============================================================
    # TELEGRAM
    # ============================================================

    telegram_bot_token: str

    telegram_community_id: str

    telegram_bot_username: str

    # ============================================================
    # EMAIL
    # ============================================================

    email_enabled: bool = False

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    smtp_from_name: str = "PayNova"
    smtp_use_tls: bool = True

    # ============================================================
    # MAINTENANCE
    # ============================================================

    maintenance_mode: bool = False

    maintenance_message: str = (
        "PayNova is currently undergoing maintenance. "
        "Please try again later."
    )

    # ============================================================
    # SETTINGS
    # ============================================================

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
