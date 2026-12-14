from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app import models  # noqa: F401 — register models
from backend.app.api.v1.router import api_router
from backend.app.core.config import get_settings
from backend.app.core.exceptions import register_exception_handlers
from backend.app.db.base import Base
from backend.app.db.session import engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.scans_dir.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SurfacePath API",
        version=settings.app_version,
        description="Attack surface discovery, exposure analysis, and path mapping",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_tags=[
            {"name": "health", "description": "Liveness"},
            {"name": "auth", "description": "Registration and JWT login"},
            {"name": "scans", "description": "Scan jobs and results"},
            {"name": "assets", "description": "Discovered hosts"},
            {"name": "findings", "description": "Exposure findings"},
        ],
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    @app.get("/", tags=["health"])
    def root() -> dict[str, str]:
        return {
            "name": "SurfacePath",
            "version": settings.app_version,
            "health": "/api/v1/health",
            "docs": "/docs",
            "api_base": "/api/v1",
        }

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
