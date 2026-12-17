"""Runtime configuration for the desktop application."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = "Bedrock Example"
    app_id: str = "bedrock-example"
    debug: bool = False
    window_width: int = 1280
    window_height: int = 800
    startup_timeout_seconds: float = 10.0

    @classmethod
    def from_environment(cls) -> "Settings":
        """Build settings from environment variables, with safe defaults."""
        return cls(
            app_name=os.getenv("BEDROCK_APP_NAME", cls.app_name),
            app_id=os.getenv("BEDROCK_APP_ID", cls.app_id),
            debug=os.getenv("BEDROCK_DEBUG", "").strip().lower() in {"1", "true", "yes"},
            window_width=_positive_int("BEDROCK_WINDOW_WIDTH", cls.window_width),
            window_height=_positive_int("BEDROCK_WINDOW_HEIGHT", cls.window_height),
            startup_timeout_seconds=_positive_float(
                "BEDROCK_STARTUP_TIMEOUT", cls.startup_timeout_seconds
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
