
from fastapi import FastAPI

from app.database import Base, engine
from app.models.task import Task
from app.models.user import User
from app.api.routes.tasks import router as tasks_router
from app.api.routes.auth import router as auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TaskFlow API",
    description="A task management REST API built with Python and FastAPI.",
    version="1.0.0"
)


app.include_router(tasks_router)
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to TaskFlow API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
