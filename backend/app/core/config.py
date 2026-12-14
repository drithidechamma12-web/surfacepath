from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    secret_key: str = "dev-only-change-me"
    database_url: str = f"sqlite:///{(ROOT_DIR / 'database' / 'surfacepath.db').as_posix()}"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    scan_allow_private_only: bool = True
    jwt_expire_minutes: int = 60
    nvd_api_key: str = ""
    mock_nmap: bool = False
    worker_poll_seconds: float = 2.0
    app_version: str = "1.0.0"
    reports_dir: Path = Field(default_factory=lambda: ROOT_DIR / "reports")
    scans_dir: Path = Field(default_factory=lambda: ROOT_DIR / "scans")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
