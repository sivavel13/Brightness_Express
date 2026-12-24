"""Root ASGI entrypoint re-exporting FastAPI app for platforms running `uvicorn main:app`."""

from app.main import app

__all__ = ["app"]
