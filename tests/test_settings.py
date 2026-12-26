import pytest

from app.errors import SettingsError
from app.settings import load_settings


def test_missing_database_url_gives_a_clear_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(SettingsError, match="DATABASE_URL"):
        load_settings(env_file=None)


def test_wrong_url_format_is_rejected_without_showing_the_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:secret@localhost/db")

    with pytest.raises(SettingsError, match="postgresql\\+psycopg") as raised:
        load_settings(env_file=None)

    assert "secret" not in str(raised.value)
