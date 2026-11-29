from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models.task import Task
from app.models.user import User
from app.api.routes.tasks import router as tasks_router
from app.api.routes.auth import router as auth_router


def create_app(*, initialize_database: bool = True) -> FastAPI:
    """Create the API application.

    Database table creation is restricted to application startup and can be
    disabled in tests so importing the application never touches the
    developer's or deployment's database.
    """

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
        version="1.1.0",
        lifespan=lifespan,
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
