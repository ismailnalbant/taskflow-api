
def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_task(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Test Task",
            "description": "Testing task creation"
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
    assert response.json()["completed"] is False


def test_get_tasks(authenticated_client):
    authenticated_client.post(
        "/tasks/",
        json={"title": "First Task"}
    )

    response = authenticated_client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_single_task(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Single Task"}
    )

    task_id = create_response.json()["id"]
    response = authenticated_client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Single Task"


def test_update_task(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Old Title"}
    )

    task_id = create_response.json()["id"]

    response = authenticated_client.put(
        f"/tasks/{task_id}",
        json={
            "title": "New Title",
            "description": "Updated description"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New Title"


def test_delete_task(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Task to Delete"}
    )

    task_id = create_response.json()["id"]
    response = authenticated_client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200

    list_response = authenticated_client.get("/tasks/")
    assert list_response.json() == []


def test_task_not_found(authenticated_client):
    response = authenticated_client.get("/tasks/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_create_task_with_empty_title(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": ""}
    )

    assert response.status_code == 422


def test_update_task_completed_status(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Complete this task"}
    )

    task_id = create_response.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"completed": True}
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True
    assert response.json()["title"] == "Complete this task"


def test_create_task_with_long_title(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "A" * 101}
    )

    assert response.status_code == 422


def test_put_replaces_all_task_fields(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Original task",
            "description": "Original description"
        }
    )
    task_id = create_response.json()["id"]

    response = authenticated_client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Replacement task",
            "description": None,
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Replacement task"
    assert response.json()["description"] is None
    assert response.json()["completed"] is True


def test_put_uses_defaults_for_omitted_optional_fields(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Original task",
            "description": "Will be cleared"
        }
    )
    task_id = create_response.json()["id"]

    response = authenticated_client.put(
        f"/tasks/{task_id}",
        json={"title": "Replaced task"}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["completed"] is False


def test_patch_rejects_null_for_non_nullable_fields(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Keep this title"}
    )
    task_id = create_response.json()["id"]

    for payload in ({"title": None}, {"completed": None}):
        response = authenticated_client.patch(
            f"/tasks/{task_id}",
            json=payload
        )
        assert response.status_code == 422


def test_patch_allows_clearing_description(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Task with description",
            "description": "Remove me"
        }
    )
    task_id = create_response.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"description": None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None


def test_users_cannot_access_or_modify_each_others_tasks(authenticated_client, client):
    first_user_token = authenticated_client.headers["Authorization"]

    create_response = authenticated_client.post(
        "/tasks/",
        json={"title": "Private task"}
    )
    task_id = create_response.json()["id"]

    register_response = client.post(
        "/auth/register",
        json={
            "username": "seconduser",
            "email": "second@example.com",
            "password": "anotherpassword123"
        }
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        data={
            "username": "seconduser",
            "password": "anotherpassword123"
        }
    )
    assert login_response.status_code == 200
    second_user_token = login_response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {second_user_token}"
    })

    assert client.get("/tasks/").json() == []
    assert client.get(f"/tasks/{task_id}").status_code == 404
    assert client.patch(
        f"/tasks/{task_id}",
        json={"title": "Stolen"}
    ).status_code == 404
    assert client.put(
        f"/tasks/{task_id}",
        json={"title": "Stolen"}
    ).status_code == 404
    assert client.delete(f"/tasks/{task_id}").status_code == 404

    client.headers.update({"Authorization": first_user_token})
    own_task_response = client.get(f"/tasks/{task_id}")
    assert own_task_response.status_code == 200
    assert own_task_response.json()["title"] == "Private task"

def test_task_schema_rejects_unknown_fields(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Valid title", "unexpected": "not accepted"}
    )

    assert response.status_code == 422


def test_task_owner_is_required_by_database_model():
    from app.models.task import Task

    assert Task.__table__.c.user_id.nullable is False
