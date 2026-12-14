from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = "postgresql+psycopg://portfolio:portfolio@localhost:5432/portfolio"
    # No defaults on purpose: the app must not start with a guessable admin login.
    admin_password: str = Field(min_length=10)
    secret_key: str = Field(min_length=32)
    cors_origins: str = ""
    upload_dir: Path = BACKEND_DIR / "uploads"
    frontend_dist: Path = BACKEND_DIR.parent / "frontend" / "dist"


settings = Settings()
