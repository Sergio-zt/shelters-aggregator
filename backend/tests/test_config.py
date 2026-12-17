import pytest
from pydantic import ValidationError

from backend.app.core.config import Settings


def test_settings_read_env_file(tmp_path, monkeypatch):
    # Docker already gives these variables, and they are more important
    # than the file, so remove them to test only the file
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("CORS_ORIGINS", raising=False)

    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql+asyncpg://user:pass@db/test\n"
        'CORS_ORIGINS=["https://example.com"]\n'
        # Not a backend setting, must be skipped without an error
        "POSTGRES_USER=shelters\n"
    )

    settings = Settings(_env_file=env_file)

    assert settings.database_url == "postgresql+asyncpg://user:pass@db/test"
    assert settings.cors_origins == ["https://example.com"]


def test_settings_need_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    # _env_file=None: don't read the real .env file
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
