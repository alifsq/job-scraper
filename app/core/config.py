from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str
    app_version: str
    app_env: Literal["development", "staging", "production"]
    debug: bool
    api_v1_prefix: str

    app_port: int = Field(validation_alias="PORT")
    database_url: str

    request_timeout: float = Field(validation_alias="SCRAPER_TIMEOUT")
    scraper_max_retries: int
    upload_dir: Path
    max_upload_size: int

    # Gmail OAuth
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str = (
        "http://localhost:8001/api/v1/email-sender/oauth/callback"
    )
    gmail_token_path: Path = BASE_DIR / "storage" / "gmail" / "token.json"


settings = Settings()
