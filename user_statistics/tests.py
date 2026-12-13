
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from problems.models import Category, Problem
from submissions.models import Submission


class StatisticsDashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123",
        )

        self.category = Category.objects.create(
            name="Python Basics",
            description="Basic Python problems.",
        )

        self.easy_problem = self.create_problem(
            title="Calculate the Sum",
            difficulty=Problem.Difficulty.EASY,
        )

        self.medium_problem = self.create_problem(
            title="Check the Number",
            difficulty=Problem.Difficulty.MEDIUM,
        )

        self.hard_problem = self.create_problem(
            title="Find the Maximum",
            difficulty=Problem.Difficulty.HARD,
        )

        self.hidden_problem = self.create_problem(
            title="Hidden Problem",
            difficulty=Problem.Difficulty.EASY,
            is_published=False,
        )

    def create_problem(
        self,
        title,
        difficulty,
        is_published=True,
    ):
        return Problem.objects.create(
            category=self.category,
            title=title,
            description="Test problem.",
            difficulty=difficulty,
            input_description="Input data.",
            output_description="Output data.",
            constraints="",
            example_input="1",
            example_output="1",
            is_published=is_published,
        )

    def create_submission(
        self,
        user,
        problem,
        status,
    ):
        return Submission.objects.create(
            user=user,
            problem=problem,
            source_code="print(1)",
            status=status,
        )

    def test_dashboard_requires_authentication(self):
        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_can_view_dashboard(self):
        self.client.login(
            username="testuser",
            password="testpassword123",
        )

        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["total_submissions"],
            0,
        )
        self.assertEqual(
            response.context["solved_problem_count"],
            0,
        )
        self.assertEqual(
            response.context["success_rate"],
            0,
        )
        self.assertEqual(
            response.context["completion_rate"],
            0,
        )

    def test_statistics_are_calculated_correctly(self):
        self.create_submission(
            self.user,
            self.easy_problem,
            Submission.Status.ACCEPTED,
        )

        self.create_submission(
            self.user,
            self.easy_problem,
            Submission.Status.ACCEPTED,
        )

        self.create_submission(
            self.user,
            self.medium_problem,
            Submission.Status.WRONG_ANSWER,
        )

        self.create_submission(
            self.user,
            self.hard_problem,
            Submission.Status.ACCEPTED,
        )

        self.create_submission(
            self.user,
            self.hidden_problem,
            Submission.Status.ACCEPTED,
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["total_submissions"],
            5,
        )

        self.assertEqual(
            response.context["accepted_count"],
            4,
        )

        self.assertEqual(
            response.context["solved_problem_count"],
            2,
        )

        self.assertEqual(
            response.context["total_problems"],
            3,
        )

        self.assertEqual(
            response.context["success_rate"],
            80.0,
        )

        self.assertEqual(
            response.context["completion_rate"],
            66.7,
        )

    def test_statistics_only_include_current_user_submissions(self):
        self.create_submission(
            self.other_user,
            self.easy_problem,
            Submission.Status.ACCEPTED,
        )

        self.create_submission(
            self.user,
            self.easy_problem,
            Submission.Status.WRONG_ANSWER,
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        self.assertEqual(
            response.context["total_submissions"],
            1,
        )

        self.assertEqual(
            response.context["accepted_count"],
            0,
        )

        self.assertEqual(
            response.context["solved_problem_count"],
            0,
        )

    def test_difficulty_statistics(self):
        self.create_submission(
            self.user,
            self.easy_problem,
            Submission.Status.ACCEPTED,
        )

        self.create_submission(
            self.user,
            self.hard_problem,
            Submission.Status.ACCEPTED,
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        difficulty_stats = response.context["difficulty_stats"]

        self.assertEqual(
            difficulty_stats,
            [
                {
                    "name": "Easy",
                    "solved": 1,
                    "total": 1,
                    "progress": 100.0,
                },
                {
                    "name": "Medium",
                    "solved": 0,
                    "total": 1,
                    "progress": 0,
                },
                {
                    "name": "Hard",
                    "solved": 1,
                    "total": 1,
                    "progress": 100.0,
                },
            ],
        )

    def test_recent_submissions_are_limited_to_five(self):
        for index in range(6):
            self.create_submission(
                self.user,
                self.easy_problem,
                Submission.Status.WRONG_ANSWER,
            )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("user_statistics:dashboard")
        )

        self.assertEqual(
            len(response.context["recent_submissions"]),
            5,
        )
