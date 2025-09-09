# Todo Service

A simple FastAPI microservice for managing todo items. The service provides endpoints to create, list, and retrieve todos using an in-memory list. It is ready for containerization with Docker.

## Table of Contents

- [Features](#features)
- [Endpoints](#endpoints)
- [Data Model](#data-model)
- [Running Locally](#running-locally)
- [Docker](#docker)
- [Testing](#testing)
- [License](#license)

## Features

- **Create Todo** – `POST /todos`
- **List Todos** – `GET /todos`
- **Get Todo by ID** – `GET /todos/{id}`
- In‑memory storage (no external database)
- Ready for container deployment

## Endpoints

| Method | Path            | Description                     | Request Body                     | Response |
|--------|-----------------|---------------------------------|----------------------------------|----------|
| POST   | `/todos`        | Create a new todo               | `{ "title": "string", "description": "string (optional)" }` | `201 Created` – `{ "id": int, "title": "string", "description": "string", "completed": false }` |
| GET    | `/todos`        | Retrieve all todos              | –                                | `200 OK` – `[{ "id": int, "title": "string", "description": "string", "completed": false }, ...]` |
| GET    | `/todos/{id}`   | Retrieve a single todo by ID    | –                                | `200 OK` – `{ "id": int, "title": "string", "description": "string", "completed": false }`<br>`404 Not Found` if the ID does not exist |

## Data Model

```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, Bread, Eggs",
  "completed": false
}
```

- `id` – Auto‑incremented integer, unique per todo.
- `title` – Short description of the task (required).
- `description` – Optional longer description.
- `completed` – Boolean flag, defaults to `false`.

## Running Locally

### Prerequisites

- Python 3.9+
- `pip` (Python package installer)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd todo_service

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Start the Service

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Interactive docs can be accessed at `http://127.0.0.1:8000/docs`.

## Docker

### Build the Image

```bash
docker build -t todo_service:latest .
```

### Run the Container

```bash
docker run -d -p 8000:8000 --name todo_service todo_service:latest
```

The service will be reachable at `http://localhost:8000`.

### Dockerfile Overview

- Uses the official Python slim image.
- Installs dependencies from `requirements.txt`.
- Copies the application code.
- Exposes port `8000`.
- Starts the app with `uvicorn`.

## Testing

The project includes a basic test suite using `pytest`.

```bash
pip install -r requirements-dev.txt
pytest
```

Tests cover:

- Creating a todo
- Listing todos
- Retrieving a todo by ID
- Handling of non‑existent IDs

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.