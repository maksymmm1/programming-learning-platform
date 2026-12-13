
from django.contrib import admin

from .models import TestCase, TestResult


@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):

    list_display = (
        "problem",
        "order",
        "is_hidden",
        "created_at",
    )

    list_filter = (
        "is_hidden",
        "problem__difficulty",
        "created_at",
    )

    search_fields = (
        "problem__title",
        "input_data",
        "expected_output",
    )

    list_editable = (
        "is_hidden",
        "order",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "problem",
        "order",
    )


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):

    list_display = (
        "submission",
        "test_case",
        "status",
        "execution_time",
    )

    list_filter = (
        "status",
        "test_case__problem",
    )

    search_fields = (
        "submission__user__username",
        "test_case__problem__title",
    )

    readonly_fields = (
        "submission",
        "test_case",
        "status",
        "actual_output",
        "execution_time",
        "error_message",
    )

    ordering = (
        "-submission__submitted_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
