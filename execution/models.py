from django.db import models


class TestCase(models.Model):

    problem = models.ForeignKey(
        "problems.Problem",
        on_delete=models.CASCADE,
        related_name="test_cases"
    )

    input_data = models.TextField(blank=True)

    expected_output = models.TextField()

    is_hidden = models.BooleanField(default=True)

    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.problem.title} - Test {self.order}"

    class Meta:
        verbose_name = "Test Case"
        verbose_name_plural = "Test Cases"
        ordering = ["order"]


class TestResult(models.Model):

    class Status(models.TextChoices):
        PASSED = "passed", "Passed"
        FAILED = "failed", "Failed"
        ERROR = "error", "Error"

    submission = models.ForeignKey(
        "submissions.Submission",
        on_delete=models.CASCADE,
        related_name="test_results"
    )

    test_case = models.ForeignKey(
        TestCase,
        on_delete=models.CASCADE,
        related_name="results"
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices
    )

    actual_output = models.TextField(blank=True)

    execution_time = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        null=True,
        blank=True
    )

    error_message = models.TextField(blank=True)

    def __str__(self):
        return f"{self.submission} - {self.test_case}"

    class Meta:
        verbose_name = "Test Result"
        verbose_name_plural = "Test Results"
        ordering = ["test_case__order"]
        constraints = [
            models.UniqueConstraint(
                fields=["submission", "test_case"],
                name="unique_submission_test_result"
            )
        ]