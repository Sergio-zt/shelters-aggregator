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

    # extra="ignore": .env also has variables for Postgres (POSTGRES_USER...),
    # they are not backend settings, so we skip them instead of failing
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
