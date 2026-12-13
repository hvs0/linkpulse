"""Application entry point: builds the FastAPI app and wires routes and startup."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import models  # noqa: F401  (imported so the tables are registered on Base)
from .db import Base, engine
from .links import router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create database tables on startup.

    `create_all` is fine for this project. Schema changes in production
    should go through migrations (for example Alembic).
    """
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="LinkPulse", version="0.1.0", lifespan=lifespan)
app.include_router(router)


@app.get("/api/health", tags=["ops"])
def health() -> dict[str, str]:
    """Liveness probe used by Docker and the load balancer."""
    return {"status": "ok"}
