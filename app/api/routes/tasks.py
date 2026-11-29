from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_user
from app.schemas.task import TaskCreate, TaskReplace, TaskResponse, TaskUpdate
from app.services import task_service


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# Create a new task
@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return task_service.create_task(
        db, task, current_user.id
    )


# Get all tasks belonging to the current user
@router.get("/", response_model=list[TaskResponse])
def get_tasks(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return task_service.get_all_tasks(
        db, current_user.id
    )


# Get a single task
@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    task = task_service.get_task_by_id(
        db, task_id, current_user.id
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


# Replace a task
@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    updated_task: TaskReplace,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    task = task_service.update_task(
        db, task_id, updated_task, current_user.id
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


# Partially update a task
@router.patch("/{task_id}", response_model=TaskResponse)
def partially_update_task(
    task_id: int,
    updated_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    update_data = updated_data.model_dump(exclude_unset=True)

    task = task_service.partially_update_task(
        db, task_id, update_data, current_user.id
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


# Delete a task
@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    deleted = task_service.delete_task(
        db, task_id, current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully"
    }
