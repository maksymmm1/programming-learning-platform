
from django.contrib import admin

from .models import Submission


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "problem",
        "status",
        "passed_tests",
        "total_tests",
        "execution_time",
        "submitted_at",
    )

    list_filter = (
        "status",
        "problem__difficulty",
        "submitted_at",
    )

    search_fields = (
        "user__username",
        "problem__title",
        "source_code",
    )

    readonly_fields = (
        "user",
        "problem",
        "source_code",
        "status",
        "execution_time",
        "passed_tests",
        "total_tests",
        "error_message",
        "submitted_at",
    )

    ordering = (
        "-submitted_at",
    )

    date_hierarchy = "submitted_at"

    def has_add_permission(self, request):
        return False
