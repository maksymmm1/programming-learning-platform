from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET
from django.shortcuts import render
from problems.models import Category

from problems.models import Problem


@require_GET
def problem_list(request):
    problems = Problem.objects.filter(
        is_published=True
    ).select_related("category")

    data = [
        {
            "id": problem.id,
            "title": problem.title,
            "category": problem.category.name,
            "difficulty": problem.difficulty,
        }
        for problem in problems
    ]

    return JsonResponse({"problems": data})


@require_GET
def problem_detail(request, problem_id):
    problem = get_object_or_404(
        Problem.objects.select_related("category"),
        id=problem_id,
        is_published=True,
    )

    data = {
        "id": problem.id,
        "title": problem.title,
        "description": problem.description,
        "category": problem.category.name,
        "difficulty": problem.difficulty,
        "input_description": problem.input_description,
        "output_description": problem.output_description,
        "constraints": problem.constraints,
        "example_input": problem.example_input,
        "example_output": problem.example_output,
    }

    return JsonResponse(data)


def problem_page_list(request):

    problems = Problem.objects.filter(
        is_published=True
    ).select_related("category")

    categories = Category.objects.all()

    selected_category = request.GET.get("category", "")
    selected_difficulty = request.GET.get("difficulty", "")

    if selected_category.isdigit():
        problems = problems.filter(
            category_id=int(selected_category)
        )

    valid_difficulties = [
        value for value, label in Problem.Difficulty.choices
    ]

    if selected_difficulty in valid_difficulties:
        problems = problems.filter(
            difficulty=selected_difficulty
        )

    context = {
        "problems": problems,
        "categories": categories,
        "difficulties": Problem.Difficulty.choices,
        "selected_category": selected_category,
        "selected_difficulty": selected_difficulty,
    }

    return render(
        request,
        "problems/problem_list.html",
        context,
    )


def problem_page_detail(request, problem_id):

    problem = get_object_or_404(
        Problem.objects.select_related("category"),
        id=problem_id,
        is_published=True,
    )

    return render(
        request,
        "problems/problem_detail.html",
        {"problem": problem},
    )
