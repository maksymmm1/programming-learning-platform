# API Documentation

## 1. Overview

The Programming Learning Platform uses Django views to process HTTP requests and provide data to the frontend.

The application exposes endpoints for retrieving programming problems and submitting solutions.

The frontend communicates with the backend using HTTP requests and JSON data.

Base URL:

```text
http://127.0.0.1:8000/
```

## 2. Programming Problems API

### Get All Programming Problems

**Endpoint:**
```http
GET /api/problems/
```

**Description:**

Returns the available programming problems.

### Get Problem Details

**Endpoint:**
```http
GET /api/problems/{problem_id}/
```

**Description:**

Returns information about a specific programming problem.

## 3. Submissions API

### Submit a Programming Solution

**Endpoint:**
```http
POST /api/submissions/
```

**Description:**

Receives a user's Python solution and starts the automatic evaluation process.

**Authentication:**

An authenticated user is required.

**Request Content-Type:**
```text
application/json
```

**Request Body:**
```json
{
    "problem_id": 1,
    "source_code": "a, b = map(int, input().split())\nprint(a + b)"
}
```

**Description of Request Fields:**

| Field | Type | Description |
|---|---|---|
| problem_id | Integer | ID of the programming problem |
| source_code | String | Submitted Python source code |

The backend validates the request, creates a submission, and executes the solution using the code execution service.

The evaluation result is returned to the frontend.

## 4. HTML Application Routes

The application also provides HTML pages rendered using Django Templates.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/problems/pages/` | Programming problems page |
| GET | `/api/problems/pages/{id}/` | Problem details and editor |
| GET | `/api/submissions/history/` | Submission history |
| GET | `/api/submissions/{id}/` | Submission details |
| GET | `/accounts/login/` | Login page |
| GET, POST | `/accounts/register/` | Registration page |
| GET | `/accounts/profile/` | User profile |
| GET | `/statistics/` | Statistics dashboard |
| GET | `/admin/` | Django administration panel |

## 5. Authentication

The application uses Django's built-in authentication system.

Authentication is required for submitting programming solutions and accessing user-specific information.

Unauthenticated submission requests are rejected by the backend.

## 6. Error Handling

The backend validates incoming requests and handles common errors.

Examples include:
- Invalid JSON request.
- Missing required fields.
- Invalid problem identifier.
- Unauthenticated submission requests.
- Nonexistent programming problems.
- Code execution errors.

## 7. Conclusion

The API connects the frontend with the backend application and enables users to retrieve programming problems, submit Python solutions, and receive automatic evaluation results.