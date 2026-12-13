from django.urls import path

from submissions import views


app_name = "submissions"


urlpatterns = [
    path(
        "",
        views.create_submission,
        name="create_submission",
    ),
    path(
        "history/",
        views.submission_history,
        name="submission_history",
    ),
    path(
        "<int:submission_id>/",
        views.submission_detail,
        name="submission_detail",
    ),
]