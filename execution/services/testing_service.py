from decimal import Decimal

from execution.models import TestResult
from execution.services.execution_service import execute_code


def normalize_output(output: str) -> str:
    """
    Normalize program output before comparison.
    """

    lines = output.strip().splitlines()

    return "\n".join(line.rstrip() for line in lines)


def check_submission(submission) -> dict:
    """
    Execute a submission against all test cases of its problem.
    Save individual test results and update the submission.
    """

    test_cases = submission.problem.test_cases.all().order_by("order")

    total_tests = test_cases.count()

    submission.status = submission.Status.RUNNING
    submission.passed_tests = 0
    submission.total_tests = total_tests
    submission.execution_time = Decimal("0")
    submission.error_message = ""

    submission.save(
        update_fields=[
            "status",
            "passed_tests",
            "total_tests",
            "execution_time",
            "error_message",
        ]
    )

    # Remove previous results if this submission is checked again.
    submission.test_results.all().delete()

    if total_tests == 0:
        submission.status = submission.Status.ERROR
        submission.error_message = "No test cases available for this problem."
        submission.save(update_fields=["status", "error_message"])

        return {
            "status": submission.status,
            "passed_tests": 0,
            "total_tests": 0,
        }

    total_execution_time = Decimal("0")
    has_wrong_answer = False
    has_error = False

    for test_case in test_cases:

        result = execute_code(
            source_code=submission.source_code,
            input_data=test_case.input_data,
        )

        execution_time = Decimal(
            str(result.get("execution_time", 0))
        )

        total_execution_time += execution_time

        actual_output = result.get("stdout", "")
        error_output = result.get("stderr", "")

        if result["status"] != "completed" or result["exit_code"] != 0:
            test_status = TestResult.Status.ERROR
            has_error = True

            error_message = (
                error_output.strip()
                or result.get("error")
                or "Program execution failed or exceeded the time limit."
            )

        elif normalize_output(actual_output) == normalize_output(
            test_case.expected_output
        ):
            test_status = TestResult.Status.PASSED
            error_message = ""

            submission.passed_tests += 1

        else:
            test_status = TestResult.Status.FAILED
            has_wrong_answer = True
            error_message = ""

        TestResult.objects.create(
            submission=submission,
            test_case=test_case,
            status=test_status,
            actual_output=actual_output,
            execution_time=execution_time,
            error_message=error_message,
        )

    if has_error:
        submission.status = submission.Status.ERROR
        submission.error_message = "One or more tests failed during execution."

    elif has_wrong_answer:
        submission.status = submission.Status.WRONG_ANSWER

    else:
        submission.status = submission.Status.ACCEPTED

    submission.execution_time = total_execution_time

    submission.save(
        update_fields=[
            "status",
            "passed_tests",
            "total_tests",
            "execution_time",
            "error_message",
        ]
    )

    return {
        "status": submission.status,
        "passed_tests": submission.passed_tests,
        "total_tests": submission.total_tests,
        "execution_time": float(total_execution_time),
    }
