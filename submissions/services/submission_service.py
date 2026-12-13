from submissions.models import Submission
from problems.models import Problem

from execution.services.testing_service import check_submission


def submit_solution(user, problem_id: int, source_code: str) -> dict:
    """
    Create a submission and check the submitted solution.
    """

    if not source_code or not source_code.strip():
        raise ValueError("Source code cannot be empty.")

    problem = Problem.objects.get(
        id=problem_id,
        is_published=True,
    )

    submission = Submission.objects.create(
        user=user,
        problem=problem,
        source_code=source_code,
    )

    try:
        result = check_submission(submission)

    except Exception as error:
        submission.status = Submission.Status.ERROR
        submission.error_message = str(error)

        submission.save(
            update_fields=["status", "error_message"]
        )

        result = {
            "status": submission.status,
            "passed_tests": submission.passed_tests,
            "total_tests": submission.total_tests,
            "error_message": submission.error_message,
        }

    return {
        "submission": submission,
        "result": result,
    }
