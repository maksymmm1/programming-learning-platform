from django.urls import path

from user_statistics import views


app_name = "user_statistics"


urlpatterns = [
    path(
        "",
        views.statistics_dashboard,
        name="dashboard",
    ),
]
