"""Runtime configuration for the desktop application."""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_APP_NAME = "Bedrock Example"
DEFAULT_APP_ID = "bedrock-example"
DEFAULT_WINDOW_WIDTH = 1280
DEFAULT_WINDOW_HEIGHT = 800
DEFAULT_STARTUP_TIMEOUT = 10.0


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = DEFAULT_APP_NAME
    app_id: str = DEFAULT_APP_ID
    debug: bool = False
    window_width: int = DEFAULT_WINDOW_WIDTH
    window_height: int = DEFAULT_WINDOW_HEIGHT
    startup_timeout_seconds: float = DEFAULT_STARTUP_TIMEOUT

    @classmethod
    def from_environment(cls) -> "Settings":
        """Build settings from environment variables, with safe defaults."""
        return cls(
            app_name=os.getenv("BEDROCK_APP_NAME", DEFAULT_APP_NAME),
            app_id=os.getenv("BEDROCK_APP_ID", DEFAULT_APP_ID),
            debug=os.getenv("BEDROCK_DEBUG", "").strip().lower() in {"1", "true", "yes"},
            window_width=_positive_int("BEDROCK_WINDOW_WIDTH", DEFAULT_WINDOW_WIDTH),
            window_height=_positive_int("BEDROCK_WINDOW_HEIGHT", DEFAULT_WINDOW_HEIGHT),
            startup_timeout_seconds=_positive_float(
                "BEDROCK_STARTUP_TIMEOUT", DEFAULT_STARTUP_TIMEOUT
            ),
        )


def _positive_int(name: str, default: int) -> int:
    value = int(os.getenv(name, default))
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _positive_float(name: str, default: float) -> float:
    value = float(os.getenv(name, default))
    if value <= 0:
        raise ValueError(f"{name} must be a positive number")
    return value
