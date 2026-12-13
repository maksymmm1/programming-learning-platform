
from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "display_name",
        "user_email",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "display_name",
    )

    list_filter = (
        "created_at",
    )

    readonly_fields = (
        "user",
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    @admin.display(description="Email")
    def user_email(self, obj):
        return obj.user.email
