from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # SQLite for local development; set to a Postgres URL in production, e.g.
    # postgresql+psycopg://user:pass@host:5432/pricewatch
    database_url: str = "sqlite:///./pricewatch.db"

    open_food_facts_base_url: str = "https://world.openfoodfacts.org"
    # Open Food Facts asks API clients to identify themselves.
    # Format: "AppName/Version (contact)". Set USER_AGENT in .env.
    user_agent: str = "PriceWatch/0.1"
    http_timeout_seconds: float = 10.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
