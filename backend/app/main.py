"""Entrypoint FastAPI untuk BELAJAR_MEMASAK_LKS_CYBER."""

from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from . import __version__, config, db, registry
from .api import router as api_router
from .labs import manager

if str(config.ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(config.ROOT_DIR))


@asynccontextmanager
async def lifespan(app: FastAPI):
    config.ensure_data_dirs()
    db.init_db()
    from labs import builder

    builder.ensure_all_built()
    registry.load_registry(force=True)
    manager.cleanup_orphans()
    yield
    manager.stop_all()


def create_app() -> FastAPI:
    app = FastAPI(
        title="BELAJAR_MEMASAK_LKS_CYBER",
        version=__version__,
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.include_router(api_router)

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        # CSP longgar hanya untuk style inline React; script tetap self-hosted.
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
        )
        return response

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="Endpoint tidak ditemukan.")
        dist = config.FRONTEND_DIST.resolve()
        if full_path:
            candidate = (dist / full_path).resolve()
            if candidate.is_file() and dist in candidate.parents:
                return FileResponse(candidate)
        index = dist / "index.html"
        if index.is_file():
            return FileResponse(index)
        return JSONResponse(
            status_code=503,
            content={
                "detail": "Frontend belum dibangun. Jalankan: npm install && npm run build (lihat README)."
            },
        )

    return app


app = create_app()
