from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

project_path = Path(__file__).parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        env_file=project_path / ".env",
        env_file_encoding="utf-8",
    )

    postgres_version: str = "18"

    # local instance: dev + test
    local_db_host: str = "localhost"
    local_db_port: int = 5432
    local_admin_user: str = ""
    local_admin_password: str = ""

    dev_db_name: str = ""
    dev_db_user: str = ""
    dev_db_password: str = ""

    test_db_name: str = ""
    test_db_user: str = ""
    test_db_password: str = ""

    # prod instance: remote server only
    prod_db_host: str = "localhost"
    prod_db_port: int = 5432
    prod_bootstrap_user: str = "postgres"
    prod_bootstrap_password: str = ""

    prod_db_name: str = ""
    prod_admin_user: str = ""
    prod_admin_password: str = ""

    prod_app_user: str = ""
    prod_app_password: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
