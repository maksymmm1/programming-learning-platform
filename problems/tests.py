
from django.test import TestCase
from django.urls import reverse

from problems.models import Category, Problem


class ProblemPagesTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Python Basics",
            description="Basic Python problems.",
        )

        self.second_category = Category.objects.create(
            name="Conditions",
            description="Conditional statements.",
        )

        self.problem = Problem.objects.create(
            category=self.category,
            title="Calculate the Sum",
            description="Calculate the sum of two numbers.",
            difficulty=Problem.Difficulty.EASY,
            input_description="Two integers.",
            output_description="The sum of two integers.",
            constraints="",
            example_input="5 7",
            example_output="12",
            is_published=True,
        )

        self.second_problem = Problem.objects.create(
            category=self.second_category,
            title="Check the Number",
            description="Check whether a number is positive.",
            difficulty=Problem.Difficulty.MEDIUM,
            input_description="One integer.",
            output_description="A message.",
            constraints="",
            example_input="5",
            example_output="Positive",
            is_published=True,
        )

        self.hidden_problem = Problem.objects.create(
            category=self.category,
            title="Hidden Problem",
            description="This problem is not published.",
            difficulty=Problem.Difficulty.HARD,
            input_description="Input data.",
            output_description="Output data.",
            constraints="",
            example_input="",
            example_output="",
            is_published=False,
        )

    def test_problem_list_page(self):
        response = self.client.get(
            reverse("problems:problem_page_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "problems/problem_list.html",
        )
        self.assertContains(response, "Calculate the Sum")
        self.assertContains(response, "Check the Number")
        self.assertNotContains(response, "Hidden Problem")

    def test_problem_detail_page(self):
        response = self.client.get(
            reverse(
                "problems:problem_page_detail",
                args=[self.problem.id],
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Calculate the Sum")
        self.assertContains(response, "Two integers.")

    def test_unpublished_problem_not_available(self):
        response = self.client.get(
            reverse(
                "problems:problem_page_detail",
                args=[self.hidden_problem.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_filter_by_difficulty(self):
        response = self.client.get(
            reverse("problems:problem_page_list"),
            {"difficulty": Problem.Difficulty.EASY},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Calculate the Sum")
        self.assertNotContains(response, "Check the Number")

    def test_filter_by_category(self):
        response = self.client.get(
            reverse("problems:problem_page_list"),
            {"category": self.category.id},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Calculate the Sum")
        self.assertNotContains(response, "Check the Number")

    def test_invalid_category_filter_is_ignored(self):
        response = self.client.get(
            reverse("problems:problem_page_list"),
            {"category": "invalid"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Calculate the Sum")
        self.assertContains(response, "Check the Number")

    def test_nonexistent_category_returns_empty_list(self):
        response = self.client.get(
            reverse("problems:problem_page_list"),
            {"category": "99999"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Calculate the Sum")
        self.assertNotContains(response, "Check the Number")

    def test_invalid_difficulty_filter_is_ignored(self):
        response = self.client.get(
            reverse("problems:problem_page_list"),
            {"difficulty": "invalid"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Calculate the Sum")
        self.assertContains(response, "Check the Number")

    def test_problem_list_api(self):
        response = self.client.get("/api/problems/")

        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(len(data["problems"]), 2)

        titles = [
            problem["title"]
            for problem in data["problems"]
        ]

        self.assertIn("Calculate the Sum", titles)
        self.assertIn("Check the Number", titles)
        self.assertNotIn("Hidden Problem", titles)

    def test_problem_detail_api(self):
        response = self.client.get(
            f"/api/problems/{self.problem.id}/"
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["title"], "Calculate the Sum")
        self.assertEqual(data["category"], "Python Basics")
        self.assertEqual(data["example_output"], "12")

    def test_unpublished_problem_not_available_through_api(self):
        response = self.client.get(
            f"/api/problems/{self.hidden_problem.id}/"
        )

        self.assertEqual(response.status_code, 404)

    def test_problem_list_api_only_allows_get(self):
        response = self.client.post("/api/problems/")

        self.assertEqual(response.status_code, 405)
