from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from execution.models import TestCase as ProblemTestCase, TestResult
from execution.services.execution_service import execute_code
from execution.services.testing_service import (
    check_submission,
    normalize_output,
)

from problems.models import Category, Problem
from submissions.models import Submission


User = get_user_model()


class ExecutionServiceTests(SimpleTestCase):

    def test_execute_simple_code(self):
        result = execute_code(
            source_code="print(2 + 3)"
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("5", result["stdout"])

    def test_execute_code_with_input(self):
        result = execute_code(
            source_code="a, b = map(int, input().split())\nprint(a + b)",
            input_data="10 20"
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("30", result["stdout"])

    def test_execute_code_with_error(self):
        result = execute_code(
            source_code="print(undefined_variable)"
        )

        self.assertEqual(result["status"], "completed")
        self.assertNotEqual(result["exit_code"], 0)

    def test_execute_code_timeout(self):
        result = execute_code(
            source_code="while True:\n    pass",
            timeout=2
        )

        self.assertEqual(result["status"], "timeout")


class TestingServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

        self.category = Category.objects.create(
            name="Test Category",
            description="Category for automated tests",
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

        self.submission = Submission.objects.create(
            user=self.user,
            problem=self.problem,
            source_code=(
                "a, b = map(int, input().split())\n"
                "print(a + b)"
            ),
        )

        self.test_case = ProblemTestCase.objects.create(
            problem=self.problem,
            input_data="5 7",
            expected_output="12",
            is_hidden=False,
            order=1,
        )

    def test_normalize_output(self):
        result = normalize_output("  12  \n")

        self.assertEqual(result, "12")

    @patch("execution.services.testing_service.execute_code")
    def test_all_tests_pass(self, mock_execute):
        mock_execute.return_value = {
            "status": "completed",
            "stdout": "12\n",
            "exit_code": 0,
            "execution_time": 0.1,
        }

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.ACCEPTED,
        )

        self.assertEqual(self.submission.passed_tests, 1)
        self.assertEqual(self.submission.total_tests, 1)

        self.assertEqual(result["status"], Submission.Status.ACCEPTED)

        self.assertEqual(
            TestResult.objects.filter(submission=self.submission).count(),
            1,
        )

    @patch("execution.services.testing_service.execute_code")
    def test_wrong_answer(self, mock_execute):
        mock_execute.return_value = {
            "status": "completed",
            "stdout": "15\n",
            "exit_code": 0,
            "execution_time": 0.1,
        }

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.WRONG_ANSWER,
        )

        self.assertEqual(self.submission.passed_tests, 0)

        self.assertEqual(
            result["status"],
            Submission.Status.WRONG_ANSWER,
        )

    @patch("execution.services.testing_service.execute_code")
    def test_execution_error(self, mock_execute):
        mock_execute.return_value = {
            "status": "completed",
            "stdout": "NameError: undefined_variable",
            "exit_code": 1,
            "execution_time": 0.1,
        }

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.ERROR,
        )

        self.assertEqual(result["status"], Submission.Status.ERROR)

        test_result = TestResult.objects.get(
            submission=self.submission,
        )

        self.assertEqual(
            test_result.status,
            TestResult.Status.ERROR,
        )

    def test_no_test_cases(self):
        self.test_case.delete()

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.ERROR,
        )

        self.assertEqual(result["total_tests"], 0)
        self.assertEqual(
            self.submission.error_message,
            "No test cases available for this problem.",
        )


    @patch("execution.services.testing_service.execute_code")
    def test_timeout_during_execution(self, mock_execute):
        mock_execute.return_value = {
            "status": "timeout",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "execution_time": 2.0,
        }

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.ERROR,
        )

        self.assertEqual(result["status"], Submission.Status.ERROR)

        test_result = TestResult.objects.get(
            submission=self.submission,
        )

        self.assertEqual(
            test_result.status,
            TestResult.Status.ERROR,
        )

    @patch("execution.services.testing_service.execute_code")
    def test_docker_execution_error(self, mock_execute):
        mock_execute.return_value = {
            "status": "error",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "execution_time": 0,
            "error": "Docker daemon unavailable.",
        }

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.ERROR,
        )

        self.assertEqual(result["status"], Submission.Status.ERROR)

        self.assertIn(
            "Docker daemon unavailable.",
            TestResult.objects.get(
                submission=self.submission,
            ).error_message,
        )

    @patch("execution.services.testing_service.execute_code")
    def test_mixed_test_results(self, mock_execute):
        ProblemTestCase.objects.create(
            problem=self.problem,
            input_data="10 25",
            expected_output="35",
            is_hidden=True,
            order=2,
        )

        mock_execute.side_effect = [
            {
                "status": "completed",
                "stdout": "12\n",
                "stderr": "",
                "exit_code": 0,
                "execution_time": 0.1,
            },
            {
                "status": "completed",
                "stdout": "wrong",
                "stderr": "",
                "exit_code": 0,
                "execution_time": 0.2,
            },
        ]

        result = check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.WRONG_ANSWER,
        )

        self.assertEqual(self.submission.passed_tests, 1)
        self.assertEqual(self.submission.total_tests, 2)

        self.assertEqual(
            result["status"],
            Submission.Status.WRONG_ANSWER,
        )

        test_results = list(
            TestResult.objects.filter(
                submission=self.submission,
            ).order_by("test_case__order")
        )

        self.assertEqual(len(test_results), 2)

        self.assertEqual(
            test_results[0].status,
            TestResult.Status.PASSED,
        )

        self.assertEqual(
            test_results[1].status,
            TestResult.Status.FAILED,
        )

    @patch("execution.services.testing_service.execute_code")
    def test_previous_results_are_replaced(self, mock_execute):
        mock_execute.return_value = {
            "status": "completed",
            "stdout": "12\n",
            "stderr": "",
            "exit_code": 0,
            "execution_time": 0.1,
        }

        check_submission(self.submission)

        self.assertEqual(
            TestResult.objects.filter(
                submission=self.submission,
            ).count(),
            1,
        )

        mock_execute.return_value = {
            "status": "completed",
            "stdout": "wrong",
            "stderr": "",
            "exit_code": 0,
            "execution_time": 0.2,
        }

        check_submission(self.submission)

        self.submission.refresh_from_db()

        self.assertEqual(
            self.submission.status,
            Submission.Status.WRONG_ANSWER,
        )

        self.assertEqual(
            TestResult.objects.filter(
                submission=self.submission,
            ).count(),
            1,
        )
