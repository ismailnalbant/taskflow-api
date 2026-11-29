# TaskFlow API

A secure RESTful task management API built with Python, FastAPI, SQLAlchemy, and JWT authentication.

## Features

- User registration and authentication
- JWT-based authentication and authorization
- Secure password hashing with Argon2
- User-specific task management and data isolation
- Create, retrieve, update, and delete tasks
- Full and partial task updates (PUT and PATCH)
- SQLite database integration
- Service Layer architecture
- Data validation with Pydantic
- Automatic API documentation with Swagger UI
- Automated testing with Pytest
- Isolated test database
- Continuous Integration with GitHub Actions

## Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- PyJWT
- pwdlib (Argon2)
- Python-dotenv
- Pytest
- HTTPX
- GitHub Actions

## Project Structure

```text
taskflow-api/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── tasks.py
│   │   │   └── auth.py
│   │   └── deps.py
│   ├── models/
│   │   ├── task.py
│   │   └── user.py
│   ├── schemas/
│   │   ├── task.py
│   │   └── user.py
│   ├── services/
│   │   ├── task_service.py
│   │   └── auth_service.py
│   ├── auth.py
│   ├── security.py
│   ├── database.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_main.py
│   └── test_auth.py
├── docs/
├── .github/
│   └── workflows/
│       └── python-tests.yml
├── requirements.txt
├── .gitignore
└── README.md
```

## Architecture

The project follows a layered architecture:

- **API Layer:** Handles HTTP requests, responses, and authentication dependencies.
- **Service Layer:** Contains business logic and database operations.
- **Model Layer:** Defines database tables using SQLAlchemy.
- **Schema Layer:** Handles request validation and response serialization using Pydantic.
- **Security Layer:** Handles password hashing, JWT creation, and token verification.

This separation improves code organization, maintainability, security, and testability.

## Authentication

TaskFlow API uses OAuth2 password flow with JWT access tokens.

- Users can register with a username, email, and password.
- Passwords are hashed using Argon2 before being stored.
- Users authenticate through the login endpoint.
- Successful login returns a JWT access token.
- Protected endpoints require a valid Bearer token.
- Each user can access and manage only their own tasks.

Access tokens expire after 30 minutes by default.

## Installation

Clone the repository:

```bash
git clone https://github.com/ismailnalbant/taskflow-api.git
cd taskflow-api
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure secret key before running the application:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Use the generated value for `SECRET_KEY`.

**Never commit your `.env` file or expose your secret key.**

## Run the Application

```bash
uvicorn app.main:app --reload
```

API URL: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate and obtain JWT token |
| GET | `/auth/me` | Retrieve current user information |

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks/` | Create a task |
| GET | `/tasks/` | List current user's tasks |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Fully update a task |
| PATCH | `/tasks/{task_id}` | Partially update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

All task endpoints require JWT authentication.

## Run Tests

```bash
pytest -v
```

The project includes automated tests for authentication, API endpoints, CRUD operations, and input validation. Tests use an isolated SQLite database.

## Continuous Integration

GitHub Actions automatically runs the test suite on pushes and pull requests targeting the `main` branch.

## Author

**Ismail Nalbant**

Computer Engineering Graduate