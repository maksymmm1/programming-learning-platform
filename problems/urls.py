from django.urls import path

from problems import views


app_name = "problems"

urlpatterns = [
    # API endpoints
    path(
        "",
        views.problem_list,
        name="problem_list",
    ),

    path(
        "<int:problem_id>/",
        views.problem_detail,
        name="problem_detail",
    ),

    # HTML pages
    path(
        "pages/",
        views.problem_page_list,
        name="problem_page_list",
    ),

    path(
        "pages/<int:problem_id>/",
        views.problem_page_detail,
        name="problem_page_detail",
    ),
]
