from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str
    default_page_size: int = Field(gt=0)
    max_page_size: int = Field(gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
