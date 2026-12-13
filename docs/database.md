# Database Design

## 1. Overview

The Programming Learning Platform uses MySQL as its relational database management system.

The database stores user information, programming problems, test cases, submitted solutions, and code evaluation results.

The database structure is designed to maintain relationships between application entities and ensure data consistency.

## 2. Main Entities

### User

The built-in Django User model stores authentication information.

Main attributes:
- id — Primary Key.
- username — User login.
- email — User email address.
- password — Hashed password.

### UserProfile

Stores additional user information.

Main attributes:
- id — Primary Key.
- user_id — Foreign Key referencing User.
- display_name — User display name.
- bio — User biography.
- created_at — Profile creation date.

Relationship: One-to-One with User.

### Category

Stores programming problem categories.

Main attributes:
- id — Primary Key.
- name — Category name.
- description — Category description.
- created_at — Creation date.

### Problem

Stores programming exercises.

Main attributes:
- id — Primary Key.
- category_id — Foreign Key referencing Category.
- title — Problem title.
- description — Problem description.
- input_description — Input description.
- output_description — Output description.
- constraints — Problem constraints.
- example_input — Example input.
- example_output — Expected example output.
- is_published — Publication status.
- created_at — Creation date.
- updated_at — Last update date.

Each problem belongs to one category.

### TestCase

Stores test cases used to evaluate submitted solutions.

Main attributes:
- id — Primary Key.
- problem_id — Foreign Key referencing Problem.
- input_data — Test input.
- expected_output — Expected program output.
- is_hidden — Indicates whether the test case is hidden.
- order — Test execution order.
- created_at — Creation date.

Each test case belongs to one programming problem.

### Submission

Stores solutions submitted by users.

Main attributes:
- id — Primary Key.
- user_id — Foreign Key referencing User.
- problem_id — Foreign Key referencing Problem.
- source_code — Submitted Python code.
- status — Submission status.
- execution_time — Total execution time.
- passed_tests — Number of passed tests.
- total_tests — Total number of tests.
- error_message — Execution error information.
- submitted_at — Submission date.

Each submission belongs to one user and one programming problem.

### TestResult

Stores the result of an individual test case execution.

Main attributes:
- id — Primary Key.
- submission_id — Foreign Key referencing Submission.
- test_case_id — Foreign Key referencing TestCase.
- status — Test result status.
- actual_output — Actual program output.
- execution_time — Test execution time.
- error_message — Test execution error information.

A unique constraint prevents duplicate results for the same submission and test case.

## 3. Entity Relationships

- User has one UserProfile.
- User can create multiple Submissions.
- Category can contain multiple Problems.
- Problem can contain multiple TestCases.
- Problem can have multiple Submissions.
- Submission can contain multiple TestResults.
- TestCase can be referenced by multiple TestResults.

## 4. Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o{ SUBMISSION : creates
    CATEGORY ||--o{ PROBLEM : contains
    PROBLEM ||--o{ TEST_CASE : contains
    PROBLEM ||--o{ SUBMISSION : receives
    SUBMISSION ||--o{ TEST_RESULT : contains
    TEST_CASE ||--o{ TEST_RESULT : evaluated_by
```

## 5. Database Design Principles

The database structure uses:
- Primary keys to uniquely identify records.
- Foreign keys to establish relationships between entities.
- One-to-One relationships for user profiles.
- One-to-Many relationships for problems, submissions, and test cases.
- Unique constraints to prevent duplicate test results.
- Relational data organization to reduce unnecessary duplication.

## 6. Conclusion

The database provides persistent storage for the main application entities and supports the complete programming exercise evaluation workflow, from user registration to submission testing and result storage.