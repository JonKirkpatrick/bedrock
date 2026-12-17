"""Start the local FastAPI service and host it in a PyWebView window.

PyWebView's GUI loop runs on the main thread. Uvicorn runs in a background
thread using a pre-bound loopback socket so the OS selects an available port
without a bind-then-rebind race.
"""

from __future__ import annotations

import logging
import socket
import sys
import threading
import time

import uvicorn
import webview

from bedrock.backend.app import create_app
from bedrock.config import Settings
from bedrock.paths import AppPaths

logger = logging.getLogger(__name__)


class LocalServer:
    """Own a Uvicorn server and the socket bound for this application instance."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.app = create_app(settings)
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(("127.0.0.1", 0))
        self.socket.listen(128)
        self.socket.setblocking(False)
        self.port = int(self.socket.getsockname()[1])
        self.server = uvicorn.Server(
            uvicorn.Config(self.app, host="127.0.0.1", port=self.port, log_level="info")
        )
        self.thread = threading.Thread(target=self._run, name="bedrock-api", daemon=True)

    def _run(self) -> None:
        self.server.run(sockets=[self.socket])

    def start(self) -> str:
        self.thread.start()
        deadline = time.monotonic() + self.settings.startup_timeout_seconds
        while time.monotonic() < deadline:
            if self.server.started:
                return f"http://127.0.0.1:{self.port}/"
            if not self.thread.is_alive():
                raise RuntimeError("The local API server exited during startup")
            time.sleep(0.05)
        self.stop()
        raise TimeoutError("The local API server did not become ready in time")

    def stop(self) -> None:
        if self.thread.is_alive():
            self.server.should_exit = True
            self.thread.join(timeout=5)
        if self.thread.is_alive():
            logger.error("Uvicorn server did not stop within the shutdown timeout")


def main() -> int:
    settings = Settings.from_environment()
    paths = AppPaths.for_app(settings.app_name, settings.app_id)
    paths.ensure_writable_directories()
    logging.basicConfig(
        filename=paths.logs / "application.log",
        level=logging.DEBUG if settings.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    server: LocalServer | None = None
    try:
        server = LocalServer(settings)
        url = server.start()
        webview.create_window(
            settings.app_name,
            url,
            width=settings.window_width,
            height=settings.window_height,
        )
        # GTK is the initial Linux target. macOS selects its native Cocoa backend.
        webview.start(
            gui="gtk" if sys.platform.startswith("linux") else None,
            debug=settings.debug,
        )
    except Exception:
        logger.exception("Desktop application failed")
        raise
    finally:
        if server is not None:
            server.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
