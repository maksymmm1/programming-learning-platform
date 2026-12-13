from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from problems.models import Problem
from submissions.models import Submission


@login_required
def statistics_dashboard(request):
    user_submissions = Submission.objects.filter(
        user=request.user
    )

    accepted_submissions = user_submissions.filter(
        status=Submission.Status.ACCEPTED
    )

    accepted_published_submissions = (
        accepted_submissions
        .filter(problem__is_published=True)
    )

    total_submissions = user_submissions.count()
    accepted_count = accepted_submissions.count()

    solved_problem_count = (
        accepted_published_submissions
        .values("problem_id")
        .distinct()
        .count()
    )

    published_problems = Problem.objects.filter(
        is_published=True
    )

    total_problems = published_problems.count()

    success_rate = (
        round(accepted_count / total_submissions * 100, 1)
        if total_submissions else 0
    )

    completion_rate = (
        round(solved_problem_count / total_problems * 100, 1)
        if total_problems else 0
    )

    difficulty_stats = []

    difficulties = [
        (Problem.Difficulty.EASY, "Easy"),
        (Problem.Difficulty.MEDIUM, "Medium"),
        (Problem.Difficulty.HARD, "Hard"),
    ]

    for difficulty_value, difficulty_name in difficulties:
        total = published_problems.filter(
            difficulty=difficulty_value
        ).count()

        solved = (
            accepted_published_submissions
            .filter(problem__difficulty=difficulty_value)
            .values("problem_id")
            .distinct()
            .count()
        )

        progress = (
            round(solved / total * 100, 1)
            if total else 0
        )

        difficulty_stats.append({
            "name": difficulty_name,
            "solved": solved,
            "total": total,
            "progress": progress,
        })

    recent_submissions = (
        user_submissions
        .select_related("problem")
        .order_by("-submitted_at")[:5]
    )

    context = {
        "total_submissions": total_submissions,
        "accepted_count": accepted_count,
        "solved_problem_count": solved_problem_count,
        "total_problems": total_problems,
        "success_rate": success_rate,
        "completion_rate": completion_rate,
        "difficulty_stats": difficulty_stats,
        "recent_submissions": recent_submissions,
    }

    return render(
        request,
        "user_statistics/dashboard.html",
        context,
    )
