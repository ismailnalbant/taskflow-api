from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskReplace


def create_task(db: Session, task_data: TaskCreate, user_id: int):
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        user_id=user_id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


def get_all_tasks(
    db: Session,
    user_id: int,
    *,
    skip: int = 0,
    limit: int = 20,
):
    return (
        db.query(Task)
        .filter(Task.user_id == user_id)
        .order_by(Task.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_task_by_id(db: Session, task_id: int, user_id: int):
    return db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id,
    ).first()


def update_task(
    db: Session,
    task_id: int,
    updated_data: TaskReplace,
    user_id: int,
):
    task = get_task_by_id(db, task_id, user_id)
    if task is None:
        return None

    task.title = updated_data.title
    task.description = updated_data.description
    task.completed = updated_data.completed
    db.commit()
    db.refresh(task)
    return task


def partially_update_task(
    db: Session,
    task_id: int,
    update_data: dict,
    user_id: int,
):
    task = get_task_by_id(db, task_id, user_id)
    if task is None:
        return None

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, user_id: int):
    task = get_task_by_id(db, task_id, user_id)
    if task is None:
        return False

    db.delete(task)
    db.commit()
    return True
