# System Architecture

## 1. Overview

Programming Learning Platform is a web application developed using the Django framework. It follows a modular architecture in which application functionality is divided into separate Django applications.

The system uses MySQL for persistent data storage and Docker containers for isolated execution of submitted Python programs.

## 2. Application Modules

### config

Responsible for the main Django project configuration:
- Application settings.
- URL routing.
- Database configuration.
- Authentication settings.

### problems

Responsible for programming exercises:
- Problem categories.
- Programming problem descriptions.
- Difficulty levels.
- Problem administration.

### users

Responsible for user management:
- User registration.
- Authentication.
- User profiles.

### submissions

Responsible for submitted programming solutions:
- Creating submissions.
- Storing source code.
- Tracking submission statuses.
- Submission history.
- Submission details.

### execution

Responsible for executing and evaluating submitted code:
- Docker container management.
- Python code execution.
- Test case processing.
- Test result storage.
- Execution time measurement.

### user_statistics

Responsible for calculating and displaying user statistics:
- Solved problems.
- Accepted submissions.
- Success rate.
- Completion rate.
- Difficulty-level statistics.

## 3. Main Technologies

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Database | MySQL |
| Frontend | HTML, CSS, JavaScript |
| Code Editor | CodeMirror 6 |
| Code Execution | Docker |
| Container Integration | Python Docker SDK |
| Version Control | Git, GitHub |

## 4. Application Architecture

The application follows a modular structure:

```text
User
  |
  v
Django Templates / Frontend
  |
  v
Django Views
  |
  v
Application Services
  |
  +-------------------+
  |                   |
  v                   v
MySQL Database    Docker Execution
                      |
                      v
                 Test Evaluation
                      |
                      v
                 Result Storage
                      |
                      v
                 User Interface
```

## 5. Code Evaluation Workflow

1. The user selects a programming problem.
2. The user writes a Python solution in the browser editor.
3. The frontend sends the solution to the backend.
4. The submission service creates a submission record.
5. The execution service starts a Docker container.
6. The submitted Python program is executed inside the container.
7. The testing service compares actual output with expected output.
8. Test results are stored in the database.
9. The submission status is updated.
10. The user receives the evaluation result.

## 6. Database

The application uses MySQL to store:
- User accounts and profiles.
- Programming problems and categories.
- Test cases.
- Programming submissions.
- Individual test results.

Detailed database relationships are documented separately in the database design documentation.

## 7. Execution Environment

Submitted Python programs are executed in Docker containers with resource restrictions and isolation settings.

This approach separates submitted code execution from the main Django application process.

The current implementation is intended for educational use and requires additional security hardening before production deployment.