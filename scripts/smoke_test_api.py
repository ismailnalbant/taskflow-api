"""Run end-to-end smoke checks against a running TaskFlow API.

Used by GitHub Actions after Docker Compose starts the API and PostgreSQL.
The script uses only Python's standard library.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid


BASE_URL = os.getenv("TASKFLOW_BASE_URL", "http://localhost:8000").rstrip("/")
RUN_ID = uuid.uuid4().hex[:12]


def request(path, method="GET", payload=None, token=None, form=False):
    headers = {}
    data = None
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(
        f"{BASE_URL}{path}", data=data, headers=headers, method=method
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            body = response.read()
            return response.status, json.loads(body) if body else None
    except urllib.error.HTTPError as exc:
        body = exc.read()
        try:
            parsed = json.loads(body) if body else None
        except json.JSONDecodeError:
            parsed = body.decode("utf-8", "replace")
        return exc.code, parsed


def expect(actual, expected, operation):
    if actual != expected:
        raise AssertionError(
            f"{operation}: expected HTTP {expected}, got {actual}"
        )


def register_and_login(username, email):
    status_code, body = request(
        "/auth/register",
        method="POST",
        payload={
            "username": username,
            "email": email,
            "password": "SmokeTest-Password-123!",
        },
    )
    expect(status_code, 201, "user registration")
    if "hashed_password" in body:
        raise AssertionError("Registration response exposed a password hash")

    status_code, body = request(
        "/auth/login",
        method="POST",
        payload={
            "username": username,
            "password": "SmokeTest-Password-123!",
        },
        form=True,
    )
    expect(status_code, 200, "user login")
    return body["access_token"]


def main():
    status_code, body = request("/health/ready")
    expect(status_code, 200, "API readiness")
    if body.get("database") != "connected":
        raise AssertionError("Readiness did not confirm database connectivity")

    first_token = register_and_login(
        f"smoke_{RUN_ID}_one", f"smoke_{RUN_ID}_one@example.test"
    )
    second_token = register_and_login(
        f"smoke_{RUN_ID}_two", f"smoke_{RUN_ID}_two@example.test"
    )

    status_code, task = request(
        "/tasks/",
        method="POST",
        payload={"title": "PostgreSQL smoke test", "description": "Created by CI"},
        token=first_token,
    )
    expect(status_code, 201, "task creation")
    task_id = task["id"]

    status_code, tasks = request("/tasks/", token=first_token)
    expect(status_code, 200, "task listing")
    if not any(item["id"] == task_id for item in tasks):
        raise AssertionError("Owner could not retrieve the created task")

    status_code, other_user_tasks = request("/tasks/", token=second_token)
    expect(status_code, 200, "second user's task listing")
    if any(item["id"] == task_id for item in other_user_tasks):
        raise AssertionError("Task ownership isolation failed")

    status_code, updated = request(
        f"/tasks/{task_id}",
        method="PATCH",
        payload={"completed": True},
        token=first_token,
    )
    expect(status_code, 200, "task partial update")
    if updated["completed"] is not True:
        raise AssertionError("Task update was not persisted")

    status_code, _ = request(
        f"/tasks/{task_id}", method="DELETE", token=first_token
    )
    expect(status_code, 200, "task deletion")

    status_code, _ = request(f"/tasks/{task_id}", token=first_token)
    expect(status_code, 404, "deleted task lookup")

    print("PostgreSQL end-to-end smoke checks passed.")


if __name__ == "__main__":
    main()
