def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_readiness_endpoint_checks_database(client):
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }


def test_create_task(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Test Task",
            "description": "Testing task creation",
        },
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
    assert response.json()["completed"] is False


def test_get_tasks(authenticated_client):
    authenticated_client.post("/tasks/", json={"title": "First Task"})
    response = authenticated_client.get("/tasks/")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_single_task(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Single Task"},
    )
    response = authenticated_client.get(f"/tasks/{created.json()['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Single Task"


def test_update_task(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Old Title"},
    )
    response = authenticated_client.put(
        f"/tasks/{created.json()['id']}",
        json={
            "title": "New Title",
            "description": "Updated description",
            "completed": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["title"] == "New Title"
    assert response.json()["completed"] is True


def test_delete_task(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Task to Delete"},
    )
    task_id = created.json()["id"]
    response = authenticated_client.delete(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json() == {"message": "Task deleted successfully"}
    assert authenticated_client.get("/tasks/").json() == []


def test_task_not_found(authenticated_client):
    response = authenticated_client.get("/tasks/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_create_task_with_empty_title(authenticated_client):
    response = authenticated_client.post("/tasks/", json={"title": ""})
    assert response.status_code == 422


def test_create_task_with_long_title(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "A" * 101},
    )
    assert response.status_code == 422


def test_create_task_rejects_unknown_fields(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Valid title", "unexpected": "not accepted"},
    )
    assert response.status_code == 422


def test_put_replaces_all_task_fields(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Original task",
            "description": "Original description",
        },
    )
    response = authenticated_client.put(
        f"/tasks/{created.json()['id']}",
        json={
            "title": "Replacement task",
            "description": None,
            "completed": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Replacement task"
    assert response.json()["description"] is None
    assert response.json()["completed"] is True


def test_put_defaults_omitted_optional_fields(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Original task",
            "description": "Will be cleared",
        },
    )
    response = authenticated_client.put(
        f"/tasks/{created.json()['id']}",
        json={"title": "Replaced task"},
    )
    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["completed"] is False


def test_put_rejects_missing_required_title(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Original task"},
    )
    response = authenticated_client.put(
        f"/tasks/{created.json()['id']}",
        json={"description": "Missing title"},
    )
    assert response.status_code == 422


def test_patch_updates_only_supplied_fields(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Keep this title",
            "description": "Keep this description",
        },
    )
    response = authenticated_client.patch(
        f"/tasks/{created.json()['id']}",
        json={"completed": True},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Keep this title"
    assert response.json()["description"] == "Keep this description"
    assert response.json()["completed"] is True


def test_patch_rejects_null_for_non_nullable_fields(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Keep this title"},
    )
    task_id = created.json()["id"]
    for payload in ({"title": None}, {"completed": None}):
        response = authenticated_client.patch(
            f"/tasks/{task_id}",
            json=payload,
        )
        assert response.status_code == 422


def test_patch_allows_clearing_description(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={
            "title": "Task with description",
            "description": "Remove me",
        },
    )
    response = authenticated_client.patch(
        f"/tasks/{created.json()['id']}",
        json={"description": None},
    )
    assert response.status_code == 200
    assert response.json()["description"] is None


def test_patch_rejects_unknown_fields(authenticated_client):
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Valid task"},
    )
    response = authenticated_client.patch(
        f"/tasks/{created.json()['id']}",
        json={"unexpected": "not accepted"},
    )
    assert response.status_code == 422


def test_task_endpoints_require_authentication(client):
    checks = [
        ("get", "/tasks/"),
        ("post", "/tasks/", {"title": "Unauthenticated"}),
    ]
    for method, url, *body in checks:
        response = getattr(client, method)(
            url,
            **({"json": body[0]} if body else {}),
        )
        assert response.status_code == 401


def test_users_cannot_access_or_modify_each_others_tasks(
    authenticated_client,
    client,
):
    first_user_token = authenticated_client.headers["Authorization"]
    created = authenticated_client.post(
        "/tasks/",
        json={"title": "Private task"},
    )
    task_id = created.json()["id"]

    registration = client.post(
        "/auth/register",
        json={
            "username": "seconduser",
            "email": "second@example.com",
            "password": "anotherpassword123",
        },
    )
    assert registration.status_code == 201

    login = client.post(
        "/auth/login",
        data={
            "username": "seconduser",
            "password": "anotherpassword123",
        },
    )
    assert login.status_code == 200
    client.headers.update({
        "Authorization": f"Bearer {login.json()['access_token']}",
    })

    assert client.get("/tasks/").json() == []
    assert client.get(f"/tasks/{task_id}").status_code == 404
    assert client.patch(
        f"/tasks/{task_id}",
        json={"title": "Stolen"},
    ).status_code == 404
    assert client.put(
        f"/tasks/{task_id}",
        json={"title": "Stolen"},
    ).status_code == 404
    assert client.delete(f"/tasks/{task_id}").status_code == 404

    client.headers.update({"Authorization": first_user_token})
    own_task = client.get(f"/tasks/{task_id}")
    assert own_task.status_code == 200
    assert own_task.json()["title"] == "Private task"


def test_task_owner_is_required_by_database_model():
    from app.models.task import Task
    assert Task.__table__.c.user_id.nullable is False

def test_app_factory_can_skip_database_initialization(monkeypatch):
    from fastapi.testclient import TestClient

    from app.database import Base
    from app.main import create_app

    def unexpected_schema_creation(*args, **kwargs):
        raise AssertionError("Test app must not initialize the configured database")

    monkeypatch.setattr(Base.metadata, "create_all", unexpected_schema_creation)
    test_app = create_app(initialize_database=False)

    with TestClient(test_app) as test_client:
        response = test_client.get("/")

    assert response.status_code == 200



def test_task_list_pagination(authenticated_client):
    for title in ("First", "Second", "Third"):
        response = authenticated_client.post("/tasks/", json={"title": title})
        assert response.status_code == 201

    first_page = authenticated_client.get("/tasks/?skip=0&limit=2")
    second_page = authenticated_client.get("/tasks/?skip=2&limit=2")

    assert [task["title"] for task in first_page.json()] == ["First", "Second"]
    assert [task["title"] for task in second_page.json()] == ["Third"]


def test_task_list_rejects_invalid_pagination(authenticated_client):
    assert authenticated_client.get("/tasks/?limit=0").status_code == 422
    assert authenticated_client.get("/tasks/?limit=101").status_code == 422
    assert authenticated_client.get("/tasks/?skip=-1").status_code == 422


def test_security_headers_are_present(client):
    response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"


def test_cors_allows_only_configured_origin(monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app

    monkeypatch.setenv("CORS_ORIGINS", "https://frontend.example.com")
    test_app = create_app(initialize_database=False)

    with TestClient(test_app) as test_client:
        allowed = test_client.options(
            "/auth/me",
            headers={
                "Origin": "https://frontend.example.com",
                "Access-Control-Request-Method": "GET",
            },
        )
        rejected = test_client.options(
            "/auth/me",
            headers={
                "Origin": "https://untrusted.example.com",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert allowed.headers["access-control-allow-origin"] == "https://frontend.example.com"
    assert "access-control-allow-origin" not in rejected.headers
