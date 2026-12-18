import secrets

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # All backend settings in one place.
    # Values come from environment variables or from the .env file,
    # the names are the same but in upper case (DATABASE_URL, CORS_ORIGINS)

    # No default value: the app must not start without a database
    database_url: str

    # Only needed for tests
    test_database_url: str | None = None

    # Sites that can send requests to the API from a browser.
    # In .env it is written as a JSON list: CORS_ORIGINS=["https://example.com"]
    cors_origins: list[str] = ["http://localhost:5173"]

    # Login for the admin panel (/admin). If they are not set,
    # nobody can log in, so the admin panel is closed by default
    admin_username: str | None = None
    admin_password: str | None = None
    # Key to sign the admin login cookie. If it is not set, a random key
    # is made on every start (then admins just log in again after a restart)
    admin_secret_key: str = Field(default_factory=lambda: secrets.token_hex(32))

    # extra="ignore": .env also has variables for Postgres (POSTGRES_USER...),
    # they are not backend settings, so we skip them instead of failing
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
