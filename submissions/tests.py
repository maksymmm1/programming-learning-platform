
import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from problems.models import Category, Problem
from submissions.models import Submission
from submissions.services.submission_service import submit_solution


User = get_user_model()


class SubmissionServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="submissionuser",
            password="testpassword123",
        )

        self.category = Category.objects.create(
            name="Python Basics",
            description="Basic Python problems.",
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

    @patch("submissions.services.submission_service.check_submission")
    def test_submit_solution(self, mock_check):
        mock_check.return_value = {
            "status": Submission.Status.ACCEPTED,
            "passed_tests": 3,
            "total_tests": 3,
            "execution_time": 0.3,
        }

        result = submit_solution(
            user=self.user,
            problem_id=self.problem.id,
            source_code="print(5 + 7)",
        )

        submission = result["submission"]

        self.assertEqual(submission.user, self.user)
        self.assertEqual(submission.problem, self.problem)
        self.assertEqual(submission.source_code, "print(5 + 7)")

        mock_check.assert_called_once_with(submission)

    def test_submit_empty_code(self):
        with self.assertRaises(ValueError):
            submit_solution(
                user=self.user,
                problem_id=self.problem.id,
                source_code="   ",
            )

        self.assertEqual(Submission.objects.count(), 0)

    def test_submit_to_unpublished_problem(self):
        self.problem.is_published = False
        self.problem.save()

        with self.assertRaises(Problem.DoesNotExist):
            submit_solution(
                user=self.user,
                problem_id=self.problem.id,
                source_code="print(5 + 7)",
            )

        self.assertEqual(Submission.objects.count(), 0)


class SubmissionAccessAndAPITests(TestCase):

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

        self.own_submission = self.create_submission(
            self.user,
            "print(5 + 7)",
        )

        self.other_submission = self.create_submission(
            self.other_user,
            "print(10 + 20)",
        )

    def create_submission(self, user, source_code):
        return Submission.objects.create(
            user=user,
            problem=self.problem,
            source_code=source_code,
            status=Submission.Status.ACCEPTED,
            passed_tests=3,
            total_tests=3,
        )

    def test_submission_history_requires_authentication(self):
        response = self.client.get(
            reverse("submissions:submission_history")
        )

        self.assertEqual(response.status_code, 302)

    def test_submission_detail_requires_authentication(self):
        response = self.client.get(
            reverse(
                "submissions:submission_detail",
                args=[self.own_submission.id],
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_user_only_sees_own_submissions(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("submissions:submission_history")
        )

        self.assertEqual(response.status_code, 200)

        submission_ids = [
            submission.id
            for submission in response.context["submissions"]
        ]

        self.assertIn(self.own_submission.id, submission_ids)
        self.assertNotIn(self.other_submission.id, submission_ids)

    def test_user_cannot_view_another_users_submission(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                "submissions:submission_detail",
                args=[self.other_submission.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_user_can_view_own_submission(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                "submissions:submission_detail",
                args=[self.own_submission.id],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_submission_api_requires_authentication(self):
        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps({
                "problem_id": self.problem.id,
                "source_code": "print(5 + 7)",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)

    def test_submission_api_rejects_invalid_json(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submissions:create_submission"),
            data="{invalid json",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_submission_api_rejects_non_object_json(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps([1, 2, 3]),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_submission_api_rejects_missing_problem_id(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps({
                "source_code": "print(5 + 7)",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_submission_api_rejects_empty_source_code(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps({
                "problem_id": self.problem.id,
                "source_code": "   ",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_submission_api_returns_404_for_unknown_problem(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps({
                "problem_id": 99999,
                "source_code": "print(1)",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)

    @patch("submissions.views.submit_solution")
    def test_submission_api_success(self, mock_submit_solution):
        self.client.force_login(self.user)

        mock_submit_solution.return_value = {
            "submission": self.own_submission,
            "result": {
                "status": Submission.Status.ACCEPTED,
                "passed_tests": 3,
                "total_tests": 3,
                "execution_time": 0.3,
            },
        }

        response = self.client.post(
            reverse("submissions:create_submission"),
            data=json.dumps({
                "problem_id": self.problem.id,
                "source_code": "print(5 + 7)",
            }),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)

        data = response.json()

        self.assertEqual(
            data["status"],
            Submission.Status.ACCEPTED,
        )
        self.assertEqual(data["passed_tests"], 3)
        self.assertEqual(data["total_tests"], 3)

        mock_submit_solution.assert_called_once()
