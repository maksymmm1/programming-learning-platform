# Programming Learning Platform

A web application for practical Python programming education with automatic code evaluation.

## About the Project

Programming Learning Platform is a web application designed to help users improve their Python programming skills through practical coding exercises.

Users can browse programming problems, write Python code directly in the browser, submit solutions, and receive automatic evaluation based on predefined test cases.

## Features

- User registration and authentication.
- User profiles.
- Programming problems organized by categories.
- Three difficulty levels: Easy, Medium, and Hard.
- Browser-based Python code editor.
- Automatic code execution and evaluation.
- Test case validation.
- Submission history.
- Detailed submission results.
- User statistics dashboard.
- Django administration panel.
- Docker-based isolated code execution.

## Technologies

**Backend:**
- Python
- Django
- MySQL

**Frontend:**
- HTML
- CSS
- JavaScript
- CodeMirror 6

**Code Execution:**
- Docker
- Python Docker SDK

**Development Tools:**
- Git
- GitHub
- PyCharm
- MySQL Workbench

## Project Structure

```text
programming_learning_platform/
│
├── config/
├── docker/
├── execution/
├── problems/
├── submissions/
├── user_statistics/
├── users/
│
├── manage.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/maksymmm1/programming-learning-platform.git
cd programming-learning-platform
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Configure the required environment variables, including your Django secret key and MySQL database credentials.

### 5. Configure MySQL

Create a MySQL database and configure its connection details in the `.env` file.

### 6. Build the Docker execution image

Make sure Docker Desktop is running.

```bash
docker build -t programming-platform-runner -f docker/Dockerfile .
```

### 7. Apply database migrations

```bash
python manage.py migrate
```

### 8. Create an administrator account

```bash
python manage.py createsuperuser
```

### 9. Run the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## Running Tests

Run the automated test suite:

```bash
python manage.py test
```

Check the Django project configuration:

```bash
python manage.py check
```

## Main Application Routes

| Route | Description |
|---|---|
| `/api/problems/pages/` | Programming problems |
| `/api/submissions/history/` | Submission history |
| `/accounts/login/` | User login |
| `/accounts/register/` | User registration |
| `/accounts/profile/` | User profile |
| `/statistics/` | Statistics dashboard |
| `/admin/` | Administration panel |

## Code Evaluation Workflow

1. A user selects a programming problem.
2. The user writes a Python solution in the browser-based editor.
3. The solution is submitted to the backend.
4. The backend creates a submission record.
5. The execution service runs the submitted code in a Docker container.
6. The testing service compares the program output with expected results.
7. The platform stores the test results and updates the submission status.
8. The user receives the evaluation results.

## Project Purpose

The project demonstrates the development of a full-stack educational web application with backend logic, database management, user authentication, automated testing, and isolated code execution.

## Security Note

The Docker execution environment includes resource restrictions and isolation settings for educational purposes. It is not intended to be used as a production-grade sandbox for arbitrary untrusted code without additional security hardening.
