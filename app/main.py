import os
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models.task import Task
from app.models.user import User
from app.api.routes.tasks import router as tasks_router
from app.api.routes.auth import router as auth_router


def create_app(*, initialize_database: bool = True) -> FastAPI:
    """Create the API application with isolated, configurable middleware."""

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        if initialize_database:
            Base.metadata.create_all(bind=engine)
        yield

    application = FastAPI(
        title="TaskFlow API",
        description=(
            "A task management REST API built with FastAPI, "
            "SQLAlchemy, and JWT authentication."
        ),
        version="1.2.0",
        lifespan=lifespan,
    )

    @application.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )
        return response

    allowed_origins = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "").split(",")
        if origin.strip()
    ]
    if allowed_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
        )

    application.include_router(tasks_router)
    application.include_router(auth_router)

    @application.get("/", tags=["General"])
    def root():
        return {
            "message": "Welcome to TaskFlow API",
            "status": "running",
        }

    @application.get("/health", tags=["General"])
    def health_check():
        """Liveness probe: confirms that the API process is responding."""
        return {"status": "healthy"}

    @application.get("/health/ready", tags=["General"])
    def readiness_check(db: Session = Depends(get_db)):
        """Readiness probe: confirms that the configured database responds."""
        try:
            db.execute(text("SELECT 1"))
        except SQLAlchemyError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database is unavailable",
            ) from exc
        return {"status": "ready", "database": "connected"}

    return application


app = create_app()
