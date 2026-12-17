from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1.endpoints import (
    applications,
    auth,
    candidates,
    companies,
    jobs,
    matching,
    resumes,
    users,
)
from app.core.config import settings
from app.database.base import Base
from app.database.session import engine
from app.utils.redis import redis_manager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    redis_manager.connect()
    # Create tables (for development; Alembic handles migrations in production)
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    redis_manager.close()
    engine.dispose()


app = FastAPI(
    title="HireSense AI",
    version="0.2.0",
    description="AI-powered recruitment and candidate-matching platform",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(companies.router, prefix="/api/v1/companies", tags=["companies"])
app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["jobs"])
app.include_router(candidates.router, prefix="/api/v1/candidates", tags=["candidates"])
app.include_router(
    applications.router, prefix="/api/v1/applications", tags=["applications"]
)
app.include_router(resumes.router, prefix="/api/v1/resumes", tags=["resumes"])
app.include_router(matching.router, prefix="/api/v1/matching", tags=["matching"])


@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy", "project": "HireSense AI"}


@app.get("/health/ready", tags=["health"])
def health_ready():
    db_status = "unhealthy"
    redis_status = "unhealthy"

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        pass

    try:
        redis_status = "healthy" if redis_manager.health_check() else "unhealthy"
    except Exception:
        pass

    overall = "healthy" if db_status == "healthy" and redis_status == "healthy" else "unhealthy"

    return {
        "status": overall,
        "database": db_status,
        "redis": redis_status,
    }
