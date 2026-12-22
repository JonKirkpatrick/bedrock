"""FastAPI application factory and starter endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from bedrock.config import Settings

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_DIR = PROJECT_ROOT / "frontend"


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the application; keep construction side-effect free for testing."""
    settings = settings or Settings.from_environment()
    app = FastAPI(title=settings.app_name, debug=settings.debug)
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
        return FileResponse(FRONTEND_DIR / "index.html")

    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")
    return app


app = create_app()
