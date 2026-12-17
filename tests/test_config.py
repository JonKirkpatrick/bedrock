import pytest

from bedrock.config import Settings


def test_settings_use_defaults(monkeypatch):
    for name in (
        "BEDROCK_APP_NAME",
        "BEDROCK_APP_ID",
        "BEDROCK_DEBUG",
        "BEDROCK_WINDOW_WIDTH",
        "BEDROCK_WINDOW_HEIGHT",
        "BEDROCK_STARTUP_TIMEOUT",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = Settings.from_environment()

    assert settings.app_name == "Bedrock Example"
    assert settings.app_id == "bedrock-example"
    assert settings.debug is False
    assert settings.window_width == 1280
    assert settings.window_height == 800


def test_settings_read_environment(monkeypatch):
    monkeypatch.setenv("BEDROCK_APP_NAME", "Example Desk")
    monkeypatch.setenv("BEDROCK_APP_ID", "example-desk")
    monkeypatch.setenv("BEDROCK_DEBUG", "true")
    monkeypatch.setenv("BEDROCK_WINDOW_WIDTH", "1440")

    settings = Settings.from_environment()

    assert settings.app_name == "Example Desk"
    assert settings.app_id == "example-desk"
    assert settings.debug is True
    assert settings.window_width == 1440


def test_settings_reject_non_positive_window_dimensions(monkeypatch):
    monkeypatch.setenv("BEDROCK_WINDOW_WIDTH", "0")

    with pytest.raises(ValueError, match="positive integer"):
        Settings.from_environment()
