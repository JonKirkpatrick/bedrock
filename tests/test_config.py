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
        "BEDROCK_SHUTDOWN_TIMEOUT",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = Settings.from_environment()

    assert settings.app_name == "Bedrock Example"
    assert settings.app_id == "bedrock-example"
    assert settings.debug is False
    assert settings.window_width == 1280
    assert settings.window_height == 800
    assert settings.startup_timeout_seconds == 10.0
    assert settings.shutdown_timeout_seconds == 5.0


def test_settings_read_environment(monkeypatch):
    monkeypatch.setenv("BEDROCK_APP_NAME", "Example Desk")
    monkeypatch.setenv("BEDROCK_APP_ID", "example-desk")
    monkeypatch.setenv("BEDROCK_DEBUG", "true")
    monkeypatch.setenv("BEDROCK_WINDOW_WIDTH", "1440")
    monkeypatch.setenv("BEDROCK_SHUTDOWN_TIMEOUT", "8.5")

    settings = Settings.from_environment()

    assert settings.app_name == "Example Desk"
    assert settings.app_id == "example-desk"
    assert settings.debug is True
    assert settings.window_width == 1440
    assert settings.shutdown_timeout_seconds == 8.5


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("window_width", 0, "window_width"),
        ("window_height", -1, "window_height"),
        ("startup_timeout_seconds", 0, "startup_timeout_seconds"),
        ("startup_timeout_seconds", float("nan"), "startup_timeout_seconds"),
        ("shutdown_timeout_seconds", -1, "shutdown_timeout_seconds"),
        ("shutdown_timeout_seconds", float("inf"), "shutdown_timeout_seconds"),
    ],
)
def test_settings_reject_invalid_direct_values(field, value, message):
    with pytest.raises(ValueError, match=message):
        Settings(**{field: value})


@pytest.mark.parametrize(
    ("environment_name", "value", "message"),
    [
        ("BEDROCK_WINDOW_WIDTH", "0", "positive integer"),
        ("BEDROCK_STARTUP_TIMEOUT", "-1", "positive finite number"),
        ("BEDROCK_SHUTDOWN_TIMEOUT", "nan", "positive finite number"),
    ],
)
def test_settings_reject_invalid_environment_values(monkeypatch, environment_name, value, message):
    monkeypatch.setenv(environment_name, value)

    with pytest.raises(ValueError, match=message):
        Settings.from_environment()
