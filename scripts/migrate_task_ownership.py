"""Safely make tasks.user_id mandatory in an existing SQLite database.

Run from the repository root:
    python -m scripts.migrate_task_ownership

The migration intentionally stops if tasks have no valid owner. It never
guesses which user should own existing data.
"""
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv


def sqlite_path(database_url: str) -> str:
    if not database_url.startswith("sqlite:///"):
        raise RuntimeError(
            "This migration supports SQLite only. Use a database-specific "
            "migration tool for other database engines."
        )

    raw_path = database_url.removeprefix("sqlite:///")
    if raw_path == ":memory:":
        raise RuntimeError("In-memory SQLite databases cannot be migrated.")

    if raw_path.startswith("/"):
        return raw_path

    return str((Path.cwd() / raw_path).resolve())


def migrate(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = OFF")
    try:
        invalid_owner_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tasks AS task
            LEFT JOIN users AS owner ON owner.id = task.user_id
            WHERE owner.id IS NULL
            """
        ).fetchone()[0]

        if invalid_owner_count:
            raise RuntimeError(
                f"Migration stopped: {invalid_owner_count} task(s) have no "
                "valid owner. Assign each task to an existing user or "
                "remove it intentionally before retrying."
            )

        connection.execute("BEGIN")
        try:
            connection.execute(
                """
                CREATE TABLE tasks_new (
                    id INTEGER NOT NULL PRIMARY KEY,
                    title VARCHAR(100) NOT NULL,
                    description VARCHAR(500),
                    completed BOOLEAN NOT NULL DEFAULT 0,
                    user_id INTEGER NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                )
                """
            )
            connection.execute(
                """
                INSERT INTO tasks_new (id, title, description, completed, user_id)
                SELECT id, title, description, completed, user_id
                FROM tasks
                """
            )
            connection.execute("DROP TABLE tasks")
            connection.execute("ALTER TABLE tasks_new RENAME TO tasks")
            connection.execute(
                "CREATE INDEX IF NOT EXISTS ix_tasks_id ON tasks (id)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS ix_tasks_user_id ON tasks (user_id)"
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
    finally:
        connection.execute("PRAGMA foreign_keys = ON")


def main() -> None:
    load_dotenv()
    database_url = os.getenv("DATABASE_URL", "sqlite:///./taskflow.db")
    path = sqlite_path(database_url)

    if not Path(path).exists():
        raise FileNotFoundError(
            f"Database file not found: {path}. Confirm DATABASE_URL."
        )

    with sqlite3.connect(path) as connection:
        migrate(connection)

    print("Migration completed: tasks.user_id is now NOT NULL.")


if __name__ == "__main__":
    main()
