import sqlite3

import pytest

from scripts.migrate_task_ownership import migrate


def create_legacy_database(connection, user_id=1):
    connection.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY)"
    )
    connection.execute(
        """
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY,
            title VARCHAR(100) NOT NULL,
            description VARCHAR(500),
            completed BOOLEAN NOT NULL DEFAULT 0,
            user_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    connection.execute("INSERT INTO users (id) VALUES (1)")
    connection.execute(
        """
        INSERT INTO tasks (id, title, description, completed, user_id)
        VALUES (1, 'Existing task', NULL, 0, ?)
        """,
        (user_id,)
    )
    connection.commit()


def test_migration_preserves_tasks_and_requires_owner():
    with sqlite3.connect(":memory:") as connection:
        create_legacy_database(connection)

        migrate(connection)

        task = connection.execute(
            "SELECT id, title, user_id FROM tasks"
        ).fetchone()
        user_id_is_required = connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()[4][3]

        assert task == (1, "Existing task", 1)
        assert user_id_is_required == 1


def test_migration_stops_when_orphan_tasks_exist():
    with sqlite3.connect(":memory:") as connection:
        create_legacy_database(connection, user_id=None)

        with pytest.raises(RuntimeError, match="no valid owner"):
            migrate(connection)

        # A failed preflight check must leave the legacy table untouched.
        task = connection.execute(
            "SELECT id, title, user_id FROM tasks"
        ).fetchone()
        assert task == (1, "Existing task", None)


def test_migration_rejects_nonexistent_owner_and_restores_foreign_keys():
    with sqlite3.connect(":memory:") as connection:
        create_legacy_database(connection, user_id=999)

        with pytest.raises(RuntimeError, match="no valid owner"):
            migrate(connection)

        task = connection.execute(
            "SELECT id, title, user_id FROM tasks"
        ).fetchone()
        foreign_keys_enabled = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

        assert task == (1, "Existing task", 999)
        assert foreign_keys_enabled == 1
