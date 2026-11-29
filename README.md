# TaskFlow API

A RESTful task management API built with Python, FastAPI, and SQLAlchemy.

## Features

- Create, retrieve, update, and delete tasks
- Full and partial task updates (PUT and PATCH)
- SQLite database integration
- Service Layer architecture
- Automatic API documentation with Swagger UI
- Data validation with Pydantic
- Automated testing with Pytest
- Isolated test database
- Continuous Integration with GitHub Actions

## Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pytest
- HTTPX
- GitHub Actions

## Project Structure

```text
taskflow-api/
├── app/
│   ├── api/
│   │   └── routes/
│   │       └── tasks.py
│   ├── models/
│   │   └── task.py
│   ├── schemas/
│   │   └── task.py
│   ├── services/
│   │   └── task_service.py
│   ├── database.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_main.py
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

- **API Layer:** Handles HTTP requests and responses.
- **Service Layer:** Contains business logic and database operations.
- **Model Layer:** Defines database tables using SQLAlchemy.
- **Schema Layer:** Handles request validation and response serialization using Pydantic.

This separation improves code organization, maintainability, and testability.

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

## Run the Application

```bash
uvicorn app.main:app --reload
```

API URL: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

## Run Tests

```bash
pytest -v
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/tasks/` | Create a task |
| GET | `/tasks/` | List all tasks |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Fully update a task |
| PATCH | `/tasks/{task_id}` | Partially update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## Testing

The project includes automated tests for API endpoints, CRUD operations, and input validation. Tests use an isolated SQLite database.

## Continuous Integration

GitHub Actions automatically runs the test suite on pushes and pull requests targeting the `main` branch.

## Author

Ismail Nalbant

Computer Engineering Graduate