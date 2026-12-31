from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="LLM_", extra="ignore")

    api_key: SecretStr
    database_url: str = Field(validation_alias="DATABASE_URL")
    base_url: str = "https://api.groq.com/openai/v1"
    model: str = "openai/gpt-oss-120b"
    max_tokens: int = 1500
    temperature: float = 0.3
    timeout: float = 30
    max_retries: int = 2


@lru_cache
def get_settings() -> Settings:
    return Settings()