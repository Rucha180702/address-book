import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.config import settings
from app.database import Base, engine
from app.routers import addresses

# Configure logging once at application entry point.
# All other modules obtain a child logger via logging.getLogger(__name__).
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Handle application startup and shutdown events."""
    logger.info(f"Starting {settings.APP_NAME}...")
    # Create database tables if they do not already exist
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified / created")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A RESTful address book API built with FastAPI and SQLite. "
        "Supports creating, updating, deleting, and querying addresses by proximity."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Mount all address routes under /api/v1
app.include_router(addresses.router, prefix="/api/v1")


@app.get("/", tags=["root"], summary="Health check")
def root() -> dict:
    """Simple health-check endpoint."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "docs": "/docs",
    }
