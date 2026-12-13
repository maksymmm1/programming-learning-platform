
from django.contrib import admin

from .models import Category, Problem
from execution.models import TestCase


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
    )

    ordering = (
        "name",
    )


class TestCaseInline(admin.TabularInline):

    model = TestCase

    extra = 1

    fields = (
        "input_data",
        "expected_output",
        "is_hidden",
        "order",
    )

    ordering = (
        "order",
    )


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "category",
        "difficulty",
        "is_published",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "category",
        "difficulty",
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "category__name",
    )

    list_editable = (
        "difficulty",
        "is_published",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = (
        TestCaseInline,
    )

    ordering = (
        "-created_at",
    )

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "title",
                    "category",
                    "difficulty",
                    "is_published",
                )
            },
        ),
        (
            "Problem Description",
            {
                "fields": (
                    "description",
                    "input_description",
                    "output_description",
                    "constraints",
                )
            },
        ),
        (
            "Example",
            {
                "fields": (
                    "example_input",
                    "example_output",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": (
                    "collapse",
                ),
            },
        ),
    )
