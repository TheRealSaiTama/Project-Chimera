# email_validator_service

## Overview
A lightweight Flask microservice that validates email addresses.  
It exposes a single POST endpoint:

```
POST /api/v1/validate_email
Content-Type: application/json
{
  "email": "user@example.com"
}
```

The service checks the email format using a regular expression and returns a JSON response indicating whether the email is valid.

## Features
- Simple Flask application
- Regex‑based email validation
- JSON request/response
- Docker ready

## Prerequisites
- Python 3.9+
- pip
- (Optional) Docker

## Installation

```bash
# Clone the repository
git clone <repository_url>
cd email_validator_service

# Create a virtual environment
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Service Locally

```bash
export FLASK_APP=app.py
export FLASK_ENV=development   # optional, enables debug mode
flask run
```

The service will be available at `http://127.0.0.1:5000`.

## API Usage

### Validate Email

**Request**

- **Method:** POST
- **URL:** `/api/v1/validate_email`
- **Headers:** `Content-Type: application/json`
- **Body:**
  ```json
  {
    "email": "user@example.com"
  }
  ```

**Response**

- **Status:** 200 OK
- **Body:**
  ```json
  {
    "valid": true
  }
  ```

If the email does not match the validation pattern:

```json
{
  "valid": false
}
```

### Error Cases
- Missing or malformed JSON → `400 Bad Request`
- Missing `email` field → `400 Bad Request`

## Testing

```bash
pytest
```

All tests are located in the `tests/` directory.

## Docker

### Build Image

```bash
docker build -t email_validator_service .
```

### Run Container

```bash
docker run -p 5000:5000 email_validator_service
```

The service will be reachable at `http://localhost:5000`.

## Project Structure

```
email_validator_service/
├── app.py               # Flask application entry point
├── validator.py         # Email validation logic
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker image definition
├── tests/
│   └── test_validator.py
└── README.md            # This file
```

## License
This project is licensed under the MIT License.