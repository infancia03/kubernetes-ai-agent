from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Kubernetes Agent"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    openrouter_api_key: str = ""
    openrouter_model: str = ""
    kubeconfig_path: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
