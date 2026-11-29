# TaskFlow API

[![CI](https://github.com/ismailnalbant/taskflow-api/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/ismailnalbant/taskflow-api/actions/workflows/python-tests.yml)
[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

A RESTful task management API built with **FastAPI**, **SQLAlchemy**, and **JWT authentication**. It demonstrates authenticated user workflows, per-user data isolation, relational persistence, automated testing, and a containerized PostgreSQL environment.

## Live demo

- **API:** https://taskflow-api-irl1.onrender.com
- **Interactive Swagger docs:** https://taskflow-api-irl1.onrender.com/docs
- **Liveness:** https://taskflow-api-irl1.onrender.com/health
- **Readiness (database check):** https://taskflow-api-irl1.onrender.com/health/ready
- **Repository:** https://github.com/ismailnalbant/taskflow-api

> **Demo environment notice:** The currently configured Render demo uses SQLite on a free instance. Local filesystem data on that type of instance is not guaranteed to persist across restarts or redeployments. Do not use this demo for real or sensitive data. The repository includes a PostgreSQL-backed Docker Compose setup and CI verification; no paid database is provisioned for the public demo.

## Highlights

- User registration, login, and current-user endpoint
- JWT bearer authentication with expiring access tokens
- Argon2 password hashing; password hashes are never returned by API schemas
- User-scoped task CRUD: users can access and modify only their own tasks
- Full replacement with PUT and partial updates with PATCH
- Validated pagination with deterministic ordering and bounded page size
- Pydantic request validation and rejection of unknown input fields
- SQLAlchemy persistence with SQLite foreign-key enforcement
- Safe SQLite ownership migration that stops rather than guessing task owners
- Configurable CORS allowlist and baseline browser security headers
- Liveness and database-readiness endpoints
- Isolated Pytest suite and PostgreSQL end-to-end smoke test
- GitHub Actions CI builds the image and verifies the API against PostgreSQL

## Technology

| Area | Technology |
|---|---|
| Language | Python 3.12 |
| API framework | FastAPI |
| ORM | SQLAlchemy |
| Databases | SQLite, PostgreSQL |
| Validation | Pydantic |
| Authentication | PyJWT, OAuth2 password flow |
| Password hashing | pwdlib, Argon2 |
| Tests | Pytest, FastAPI TestClient |
| Containers | Docker, Docker Compose |
| CI | GitHub Actions |
| Demo hosting | Render |

## Architecture

The application uses an API / service / data separation:

- **API layer** — HTTP routing, dependency injection, authentication and response handling.
- **Service layer** — user authentication and task operations.
- **Data layer** — SQLAlchemy models, sessions, and database engine.
- **Schema layer** — Pydantic input and output contracts.

The FastAPI app is created with `create_app()`. Database schema initialization runs in the application lifespan, and tests use a separate temporary SQLite database.

## Project structure

```text
taskflow-api/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   └── tasks.py
│   │   └── deps.py
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   └── security.py
├── scripts/
│   ├── migrate_task_ownership.py
│   └── smoke_test_api.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_main.py
│   └── test_migrations.py
├── .github/workflows/python-tests.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## API reference

All task endpoints require a bearer token. Obtain one from `POST /auth/login` and send it as `Authorization: Bearer <access_token>`.

### General

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome/status |
| GET | `/health` | Liveness probe |
| GET | `/health/ready` | Database readiness probe |

### Authentication

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Create an account |
| POST | `/auth/login` | Public | Obtain a JWT access token |
| GET | `/auth/me` | Bearer token | Return the current user |

Registration JSON:

```json
{
  "username": "sampleuser",
  "email": "sample@example.com",
  "password": "replace-with-a-strong-password"
}
```

The login endpoint accepts OAuth2 form fields (`username` and `password`), as exposed by Swagger's Authorize flow.

### Tasks

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/tasks/?skip=0&limit=20` | List the current user's tasks |
| POST | `/tasks/` | Create a task |
| GET | `/tasks/{task_id}` | Retrieve one owned task |
| PUT | `/tasks/{task_id}` | Replace a task |
| PATCH | `/tasks/{task_id}` | Update supplied fields only |
| DELETE | `/tasks/{task_id}` | Delete an owned task |

Task creation JSON:

```json
{
  "title": "Prepare portfolio",
  "description": "Review and document the API"
}
```

Pagination accepts `skip >= 0` and `1 <= limit <= 100` (default: 20). A task owned by another user is treated as not found.

## Run locally (without Docker)

### 1. Clone and enter the repository

```bash
git clone https://github.com/ismailnalbant/taskflow-api.git
cd taskflow-api
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies and configure the environment

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`. Generate a strong secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Set the generated value as `SECRET_KEY` in `.env`. The default local database is `sqlite:///./taskflow.db`.

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Secret used to sign JWTs; use a unique, random value |
| `ALGORITHM` | No | JWT signing algorithm (default: HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Access-token lifetime (default: 30 minutes) |
| `DATABASE_URL` | No | SQLAlchemy database URL (default: local SQLite file) |
| `CORS_ORIGINS` | No | Comma-separated allowed frontend origins |

Never commit `.env` or expose production secrets.

### 4. Start the API

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Readiness: http://127.0.0.1:8000/health/ready

## Tests

Run the isolated automated test suite:

```bash
pytest -v
```

Tests use a temporary SQLite database and do not initialize or modify the configured local/deployment database. Coverage includes authentication, validation, CRUD behavior, user isolation, pagination, security headers, CORS configuration, health checks, and safe SQLite migration behavior.

The CI workflow additionally runs `scripts/smoke_test_api.py` against the PostgreSQL-backed container stack. It verifies registration, login, task creation, ownership isolation, PATCH, and DELETE.

## Docker Compose (optional)

Docker is **not required** for normal local development or for GitHub-hosted CI. To run the API with PostgreSQL locally, install Docker Desktop, copy `.env.example` to `.env`, and set strong values for `SECRET_KEY` and `POSTGRES_PASSWORD`. Then run:

```bash
docker compose up --build
```

The API is available at http://localhost:8000. PostgreSQL data is stored in the `postgres_data` volume. Stop the containers with `docker compose down`. Only use `docker compose down -v` when you intentionally want to delete that local database volume.

## Continuous integration

On pushes to `main` and pull requests targeting `main`, GitHub Actions:

1. Installs the pinned dependencies and runs Pytest.
2. Builds the Docker image.
3. Starts the API and PostgreSQL with Docker Compose on a temporary GitHub-hosted runner.
4. Confirms the API is connected to PostgreSQL (not SQLite).
5. Runs the end-to-end smoke test.
6. Tears down the containers and temporary database volume.

These hosted checks do not require Docker on the developer's computer and do not provision paid cloud resources.

## Database migration and deployment notes

The ownership migration script is for existing SQLite databases only. Back up the database before running it:

```bash
python -m scripts.migrate_task_ownership
```

It stops if tasks have no valid owner; it does not assign records to an arbitrary account. For PostgreSQL, use a database-specific migration process rather than this SQLite script.

The app reads `DATABASE_URL` when configured and otherwise defaults to SQLite. A durable production deployment should use a managed PostgreSQL service, a securely configured connection URL, backups, and a reviewed migration plan. The public Render demo intentionally remains on its existing free SQLite configuration; no database migration or paid resource has been performed.

## Security

- Keep secrets in environment variables and rotate any secret that has been exposed.
- Use HTTPS in deployed environments.
- Restrict `CORS_ORIGINS` to trusted frontend origins when browser clients are used.
- Do not use the free demo for real user data.
- Report suspected vulnerabilities privately; see [SECURITY.md](SECURITY.md).

## Maintainer

**Ismail Nalbant** — Computer Engineering Graduate

- GitHub: https://github.com/ismailnalbant
- LinkedIn: https://tr.linkedin.com/in/ismail-nalbant-946525452
