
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
