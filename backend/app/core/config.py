from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]  # backend/

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    secret_key: str = "dev-secret-change-me-dev-secret-change-me"
    database_url: str = f"sqlite:///{ROOT / 'data' / 'app.db'}"

settings = Settings()
