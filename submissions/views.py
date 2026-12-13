import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from problems.models import Problem
from submissions.services.submission_service import submit_solution

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from submissions.models import Submission


@require_POST
def create_submission(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required."},
            status=401,
        )

    try:
        data = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"error": "Invalid JSON data."},
            status=400,
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {"error": "JSON data must be an object."},
            status=400,
        )

    problem_id = data.get("problem_id")
    source_code = data.get("source_code")

    if not isinstance(problem_id, int) or isinstance(problem_id, bool):
        return JsonResponse(
            {"error": "A valid problem_id is required."},
            status=400,
        )

    if not isinstance(source_code, str) or not source_code.strip():
        return JsonResponse(
            {"error": "Source code cannot be empty."},
            status=400,
        )

    try:
        result = submit_solution(
            user=request.user,
            problem_id=problem_id,
            source_code=source_code,
        )

    except Problem.DoesNotExist:
        return JsonResponse(
            {"error": "Problem not found."},
            status=404,
        )

    submission = result["submission"]
    check_result = result["result"]

    test_results = []

    for test_result in submission.test_results.select_related(
        "test_case"
    ).order_by("test_case__order"):

        test_results.append({
            "test_number": len(test_results) + 1,
            "status": test_result.status,
            "execution_time": float(
                test_result.execution_time
            ),
            "error_message": test_result.error_message,
        })

    return JsonResponse(
        {
            "submission_id": submission.id,
            "status": check_result["status"],
            "passed_tests": check_result["passed_tests"],
            "total_tests": check_result["total_tests"],
            "execution_time": check_result.get("execution_time"),
            "test_results": test_results,
        },
        status=201,
    )


@login_required
def submission_history(request):
    submissions = (
        Submission.objects
        .filter(user=request.user)
        .select_related("problem", "problem__category")
        .order_by("-submitted_at")
    )

    return render(
        request,
        "submissions/submission_history.html",
        {
            "submissions": submissions,
        },
    )


@login_required
def submission_detail(request, submission_id):
    submission = get_object_or_404(
        Submission.objects
        .filter(user=request.user)
        .select_related("problem", "problem__category")
        .prefetch_related("test_results__test_case"),
        id=submission_id,
    )

    return render(
        request,
        "submissions/submission_detail.html",
        {
            "submission": submission,
            "test_results": submission.test_results.all(),
        },
    )