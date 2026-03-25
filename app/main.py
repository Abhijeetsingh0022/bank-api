"""
Application entry point.
Registers routers, sets up CORS, creates DB tables on startup,
and exposes a health-check endpoint.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import banks, branches


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all tables on startup (idempotent — won't overwrite existing data)."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_TITLE,
    version=settings.APP_VERSION,
    description=(
        "REST API to query Indian bank branches. "
        "Filter by state/city, search by name, or look up by IFSC code."
    ),
    lifespan=lifespan,
)

# Allow all origins in dev — tighten this list in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(banks.router)
app.include_router(branches.router)


@app.api_route("/", methods=["GET", "HEAD"], tags=["Health"])
def root():
    """Basic root endpoint so base URL does not return 404."""
    return {"message": "Bank Branch API is running", "docs": "/docs", "health": "/health"}


@app.api_route("/health", methods=["GET", "HEAD"], tags=["Health"])
def health_check():
    """Simple liveness probe — useful for deployment platforms."""
    return {"status": "ok", "version": settings.APP_VERSION}
