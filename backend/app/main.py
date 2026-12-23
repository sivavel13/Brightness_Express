"""FastAPI entrypoint for the Brightness Express storefront backend."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator, Dict
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import init_db
from .routes.catalog import router as catalog_router
from .routes.customers import router as customers_router
from .routes.newsletter import router as newsletter_router
from .routes.orders import router as orders_router
from .seed import seed_if_empty

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize SQLite schema and seed initial catalogue on startup."""
    init_db()
    seed_if_empty()
    yield

app = FastAPI(
    title="Brightness Express Storefront API",
    version="1.0.0",
    lifespan=lifespan,
)

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]
cors_env = os.getenv("CORS_ORIGINS", "")
allow_origins = (
    [origin.strip() for origin in cors_env.split(",") if origin.strip()]
    if cors_env
    else DEFAULT_CORS_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.include_router(catalog_router)
app.include_router(newsletter_router)
app.include_router(customers_router)
app.include_router(orders_router)

@app.get("/api/health", tags=["health"])
def health_check() -> Dict[str, str]:
    """Verify the API service is running."""
    return {"status": "ok"}
