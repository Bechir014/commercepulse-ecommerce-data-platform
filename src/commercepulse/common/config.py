"""Environment-backed application configuration."""

from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict


class Settings(BaseSettings):
    """Settings shared by ingestion, orchestration, API, and dashboard."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str | None = None
    postgres_db: str = "commercepulse"
    postgres_user: str = "commercepulse"
    postgres_password: str = Field(default="change_me_locally", repr=False)
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    cp_data_mode: str = "synthetic"
    cp_log_level: str = "INFO"
    cp_api_url: str = "http://localhost:8000"
    project_root: Path = Path(__file__).resolve().parents[3]

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Treat the project .env as authoritative for the local Compose stack."""
        return init_settings, dotenv_settings, env_settings, file_secret_settings

    @property
    def raw_data_dir(self) -> Path:
        return self.project_root / "data" / "raw" / "olist"

    @property
    def sample_data_dir(self) -> Path:
        return self.project_root / "data" / "sample" / "olist"

    @property
    def dbt_dir(self) -> Path:
        return self.project_root / "dbt"

    @property
    def sqlalchemy_url(self) -> str:
        """Build one connection URL from the same variables used by Compose."""
        if self.database_url:
            return self.database_url
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql+psycopg://{user}:{password}@"
            f"{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    """Return a cached configuration instance."""
    return Settings()

