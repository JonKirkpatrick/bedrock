"""FastAPI application factory and starter endpoints."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import ExitStack, asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from bedrock.config import Settings
from bedrock.runtime_resources import frontend_directory


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the application; keep construction side-effect free for testing."""
    settings = settings or Settings.from_environment()
    resource_stack = ExitStack()
    frontend_path = resource_stack.enter_context(frontend_directory())

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            resource_stack.close()

    app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
    app.state.settings = settings

    @app.get("/api/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "application": settings.app_id}

    @app.get("/api/identity", tags=["system"])
    async def identity() -> dict[str, str]:
        return {
            "name": settings.identity.name,
            "id": settings.identity.app_id,
            "description": settings.identity.description,
        }

    @app.get("/", include_in_schema=False)
    async def index() -> FileResponse:
        return FileResponse(frontend_path / "index.html")

    app.mount("/assets", StaticFiles(directory=frontend_path / "assets"), name="assets")
    return app


app = create_app()
