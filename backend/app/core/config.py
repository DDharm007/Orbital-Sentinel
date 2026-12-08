from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Orbital Sentinel"
    app_env: str = "development"
    log_level: str = "INFO"
    frontend_origin: str = "http://localhost:3000"
    database_url: str = "postgresql://orbital:orbital@localhost:5432/orbital"
    data_root: str = "./data"
    artifact_root: str = "./artifacts"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
