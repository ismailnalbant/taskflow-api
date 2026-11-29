# TaskFlow API

A RESTful Task Management API built with **FastAPI**, **SQLAlchemy**, and **JWT Authentication**. The project provides secure user authentication and user-specific task management through a clean, service-oriented architecture.

## Live Demo

The TaskFlow API is deployed and accessible online.

- **Live API:** https://taskflow-api-irl1.onrender.com
- **Swagger Documentation:** https://taskflow-api-irl1.onrender.com/docs
- **Liveness Check:** https://taskflow-api-irl1.onrender.com/health
- **Readiness Check:** https://taskflow-api-irl1.onrender.com/health/ready
- **GitHub Repository:** https://github.com/ismailnalbant/taskflow-api

The live API has been tested successfully, including user registration, JWT authentication, and task creation.

## Features

- User registration and authentication
- JWT-based authentication using OAuth2 password flow
- Secure password hashing with Argon2
- User-specific task management with mandatory task ownership and data isolation
- SQLite foreign-key enforcement and safe ownership migration
- Create, read, update, and delete tasks (CRUD)
- Stable, user-scoped task pagination with bounded page sizes
- Partial task updates with PATCH
- SQLAlchemy ORM integration
- Pydantic request and response validation
- Service Layer architecture
- Interactive API documentation with Swagger UI
- Automated tests with Pytest
- Isolated test database
- Continuous Integration with GitHub Actions
- Configurable CORS and baseline browser security headers
- Docker image and PostgreSQL development stack
- Cloud deployment with Render

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | Web framework |
| SQLAlchemy | ORM |
| SQLite / PostgreSQL | Database (SQLite for the demo, PostgreSQL for containerized/prod deployments) |
| Pydantic | Data validation |
| PyJWT | JWT authentication |
| pwdlib | Password hashing |
| Argon2 | Password hashing algorithm |
| python-dotenv | Environment configuration |
| Pytest | Automated testing |
| HTTPX | API testing |
| GitHub Actions | Continuous Integration |
| Render | Cloud deployment |

## Project Structure

```text
taskflow-api/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   └── tasks.py
│   │   └── deps.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   └── task.py
│   │
│   ├── schemas/
│   │   ├── user.py
│   │   └── task.py
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   └── task_service.py
│   │
│   ├── auth.py
│   ├── security.py
│   ├── database.py
│   └── main.py
│
├── scripts/
│   └── migrate_task_ownership.py
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_main.py
│   └── test_migrations.py
│
├── .github/
│   └── workflows/
│       └── python-tests.yml
│
├── .env.example
├── .gitignore
├── .python-version
├── requirements.txt
└── README.md
```

## Architecture

The application follows a Service Layer architecture to separate API endpoints, business logic, and database operations. The FastAPI application is created through `create_app()`. Database schema creation runs during application lifespan startup (not module import), and tests create an isolated app with schema initialization disabled.

- **API Layer:** Handles HTTP requests and responses.
- **Service Layer:** Contains authentication and task management business logic.
- **Model Layer:** Defines database models using SQLAlchemy.
- **Schema Layer:** Validates request and response data with Pydantic.

## Authentication

The API uses JWT (JSON Web Tokens) to secure protected endpoints.

1. Users register with a username, email, and password.
2. Passwords are hashed using Argon2 before storage.
3. Users authenticate through the login endpoint.
4. A JWT access token is generated after successful authentication.
5. Protected endpoints validate the token and identify the current user.

Each user's tasks are associated with their user ID, ensuring that users can only access their own tasks.

## API Endpoints

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status |
| GET | `/health` | Liveness check (API process) |
| GET | `/health/ready` | Readiness check (database connectivity) |

### Authentication

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Authenticate and receive JWT | No |
| GET | `/auth/me` | Get current user information | Yes |

### Tasks

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/tasks/?skip=0&limit=20` | List current user's tasks with pagination (limit 1–100) | Yes |
| POST | `/tasks/` | Create a task | Yes |
| GET | `/tasks/{task_id}` | Get a task by ID | Yes |
| PUT | `/tasks/{task_id}` | Replace a task | Yes |
| PATCH | `/tasks/{task_id}` | Partially update a task | Yes |
| DELETE | `/tasks/{task_id}` | Delete a task | Yes |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ismailnalbant/taskflow-api.git
cd taskflow-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` in the project root, then replace the placeholder secret with a generated value:

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./taskflow.db
```

Generate a secure secret key using Python:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Replace `your-secret-key` with the generated value.

**Important:** Never commit your `.env` file or expose your secret key publicly.

### 5. Database migration (existing SQLite databases only)

Back up `taskflow.db` before running a migration. The ownership migration stops safely if it finds tasks without an owner; it never assigns existing tasks to an arbitrary user. First resolve those records manually, then run:

```bash
python -m scripts.migrate_task_ownership
```

New databases created from the current models require a task owner automatically. SQLite foreign-key checks are enabled for every application connection.

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

The tests use an isolated temporary SQLite database. The test application disables startup schema creation, so importing the app and running the test suite does not create or modify tables in the configured development or deployment database.

The suite covers authentication, duplicate registrations, token validation, task CRUD, user isolation, PUT/PATCH semantics, input validation, health/readiness endpoints, and safe SQLite ownership migrations. Run `pytest -v` locally; GitHub Actions runs the same suite for pushes and pull requests.

## Continuous Integration

GitHub Actions automatically validates changes pushed to the `main` branch and pull requests targeting `main`.

The workflow includes:

- Installing the pinned Python dependencies and running the complete Pytest suite.
- Building the production Docker image.
- Starting the API and PostgreSQL with Docker Compose on the GitHub-hosted runner.
- Verifying that the API is using PostgreSQL (not the fallback SQLite database).
- Running end-to-end checks for registration, login, task creation, listing, user data isolation, PATCH, and DELETE.
- Stopping the temporary containers and removing the CI database volume.

Docker is not required on a developer's computer to run these hosted CI checks. The workflow uses GitHub's temporary runner and does not create paid cloud resources.

## Docker Compose (API + PostgreSQL)

Docker is optional for local development. To run the containerized stack, install Docker Desktop, copy `.env.example` to `.env`, and set strong values for `SECRET_KEY` and `POSTGRES_PASSWORD`. Then run:

```bash
docker compose up --build
```

The API is available at `http://localhost:8000`. PostgreSQL data is stored in the named `postgres_data` volume. Stop the stack with `docker compose down`; use `docker compose down -v` only when you intentionally want to delete the local database volume.

## Deployment

The application is deployed on Render. Python is pinned through `.python-version` so local development, GitHub Actions, and Render use the same interpreter version. The app reads `DATABASE_URL` when provided and otherwise uses `sqlite:///./taskflow.db`. For a durable deployment, provision a managed PostgreSQL database and set `DATABASE_URL` to its SQLAlchemy URL using the `postgresql+psycopg://` driver. Back up existing data and plan a reviewed migration before changing a live database engine; do not point a PostgreSQL URL at an SQLite database or assume SQLite data is copied automatically.

- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Environment variables are configured through the Render dashboard.

**Note:** The current deployment uses SQLite on Render's free instance. The free instance does not provide persistent local storage by default, so database contents may not survive restarts or redeployments. This is suitable for a portfolio demonstration, not production data storage. Do not store real user data in this demo deployment.

## Author

**Ismail Nalbant**

Computer Engineering Graduate

- GitHub: https://github.com/ismailnalbant
- LinkedIn: https://tr.linkedin.com/in/ismailnalbant