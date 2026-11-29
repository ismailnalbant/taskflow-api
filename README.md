@"
# TaskFlow API

A RESTful task management API built with Python, FastAPI, and SQLAlchemy.

## Features

- Create, retrieve, update, and delete tasks
- SQLite database integration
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

    taskflow-api/
    ├── app/
    │   ├── api/routes/
    │   ├── models/
    │   ├── schemas/
    │   ├── services/
    │   ├── database.py
    │   └── main.py
    ├── tests/
    ├── docs/
    ├── .github/workflows/
    ├── requirements.txt
    └── README.md

## Installation

Clone the repository:

    git clone https://github.com/YOUR_USERNAME/taskflow-api.git
    cd taskflow-api

Create a virtual environment:

    python -m venv venv

Activate the virtual environment on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run the Application

    uvicorn app.main:app --reload

API URL: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

## Run Tests

    pytest -v

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/tasks/` | Create a task |
| GET | `/tasks/` | List all tasks |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## Testing

The project includes automated tests for API endpoints and CRUD operations. Tests use an isolated SQLite database.

## Continuous Integration

GitHub Actions automatically runs the test suite on pushes and pull requests targeting the `main` branch.

## Author

Ismail Nalbant

Computer Engineering Graduate
"@ | Set-Content -Path README.md -Encoding utf8