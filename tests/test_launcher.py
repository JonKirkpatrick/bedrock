import json
import threading
import time
from urllib.request import urlopen

import pytest

from bedrock.config import Settings
from bedrock.desktop import launcher
from bedrock.desktop.launcher import LocalServer, ServerState


def test_local_server_starts_serves_health_and_stops():
    server = LocalServer(
        Settings(
            app_id="lifecycle-test",
            startup_timeout_seconds=3,
            shutdown_timeout_seconds=3,
        )
    )

    url = server.start()
    assert server.state is ServerState.RUNNING
    assert server.port is not None

    with urlopen(f"{url}api/health", timeout=1) as response:
        assert response.status == 200
        assert json.loads(response.read()) == {
            "status": "ok",
            "application": "lifecycle-test",
        }

    server.stop()

    assert server.state is ServerState.STOPPED
    assert server.thread is not None and not server.thread.is_alive()
    assert server.socket is None


def test_stop_before_start_is_safe_and_consumes_instance():
    server = LocalServer(Settings())

    server.stop()

    assert server.state is ServerState.STOPPED
    with pytest.raises(RuntimeError, match="single-use"):
        server.start()


def test_repeated_stop_is_safe():
    server = LocalServer(Settings(shutdown_timeout_seconds=3))
    server.start()

    server.stop()
    server.stop()

    assert server.state is ServerState.STOPPED


def test_server_instance_cannot_be_restarted():
    server = LocalServer(Settings(shutdown_timeout_seconds=3))
    server.start()
    server.stop()

    with pytest.raises(RuntimeError, match="single-use"):
        server.start()


def test_startup_failure_releases_socket(monkeypatch):
    class FailingServer:
        def __init__(self, config):
            self.should_exit = False
            self.started = False

        def run(self, sockets):
            raise RuntimeError("simulated startup failure")

    monkeypatch.setattr(launcher.uvicorn, "Server", FailingServer)
    server = LocalServer(Settings(startup_timeout_seconds=1))

    with pytest.raises(RuntimeError, match="exited during startup"):
        server.start()

    assert server.state is ServerState.FAILED
    assert server.socket is None
    assert server.thread is not None and not server.thread.is_alive()


def test_startup_timeout_requests_shutdown_and_releases_socket(monkeypatch):
    class WaitingServer:
        def __init__(self, config):
            self.should_exit = False
            self.started = False

        def run(self, sockets):
            while not self.should_exit:
                time.sleep(0.005)

    monkeypatch.setattr(launcher.uvicorn, "Server", WaitingServer)
    server = LocalServer(
        Settings(startup_timeout_seconds=0.1, shutdown_timeout_seconds=1)
    )

    with pytest.raises(TimeoutError, match="did not become ready"):
        server.start()

    assert server.state is ServerState.FAILED
    assert server.socket is None
    assert server.thread is not None and not server.thread.is_alive()


def test_shutdown_timeout_is_reported(monkeypatch):
    release_thread = threading.Event()

    class UnresponsiveServer:
        def __init__(self, config):
            self.should_exit = False
            self.started = True

        def run(self, sockets):
            release_thread.wait()

    monkeypatch.setattr(launcher.uvicorn, "Server", UnresponsiveServer)
    monkeypatch.setattr(LocalServer, "_health_check", lambda self, url: True)
    server = LocalServer(
        Settings(startup_timeout_seconds=1, shutdown_timeout_seconds=0.05)
    )

    server.start()
    with pytest.raises(TimeoutError, match="did not stop"):
        server.stop()

    assert server.state is ServerState.FAILED
    assert server.thread is not None and server.thread.is_alive()
    assert server.socket is None

    release_thread.set()
    server.thread.join(timeout=1)
    server.stop()
    assert server.state is ServerState.STOPPED


def test_health_check_rejects_valid_json_with_wrong_shape(monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def read(self):
            return b"[]"

    monkeypatch.setattr(launcher, "urlopen", lambda *args, **kwargs: Response())
    server = LocalServer(Settings())

    assert server._health_check("http://127.0.0.1:12345/") is False


def test_backend_monitor_destroys_window_after_unexpected_exit(caplog):
    class DeadThread:
        @staticmethod
        def is_alive():
            return False

    class Server:
        thread = DeadThread()
        _thread_error = RuntimeError("simulated backend crash")

    class Window:
        destroyed = False

        def destroy(self):
            self.destroyed = True

    window = Window()
    launcher._monitor_server(window, Server(), threading.Event())

    assert window.destroyed is True
    assert "stopped unexpectedly" in caplog.text


def test_backend_monitor_exits_when_window_is_already_closed():
    class Server:
        thread = None
        _thread_error = None

    class Window:
        destroyed = False

        def destroy(self):
            self.destroyed = True

    stop_event = threading.Event()
    stop_event.set()
    window = Window()

    launcher._monitor_server(window, Server(), stop_event)

    assert window.destroyed is False


def test_main_preserves_original_exception_if_cleanup_fails(monkeypatch, tmp_path):
    class Paths:
        logs = tmp_path

        @staticmethod
        def ensure_writable_directories():
            pass

    class FailingServer:
        def __init__(self, settings):
            pass

        @staticmethod
        def start():
            raise RuntimeError("primary startup failure")

        @staticmethod
        def stop():
            raise TimeoutError("secondary cleanup failure")

    monkeypatch.setattr(launcher.Settings, "from_environment", lambda: Settings())
    monkeypatch.setattr(launcher.AppPaths, "for_app", lambda *args: Paths())
    monkeypatch.setattr(launcher.logging, "basicConfig", lambda **kwargs: None)
    monkeypatch.setattr(launcher, "LocalServer", FailingServer)

    with pytest.raises(RuntimeError, match="primary startup failure"):
        launcher.main()
