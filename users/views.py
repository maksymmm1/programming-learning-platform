from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from users.forms import RegistrationForm, ProfileForm
from users.models import UserProfile


def register(request):
    if request.user.is_authenticated:
        return redirect("users:profile")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            UserProfile.objects.create(
                user=user,
                display_name=user.username,
            )

            login(request, user)

            return redirect("users:profile")

    else:
        form = RegistrationForm()

    return render(
        request,
        "users/register.html",
        {"form": form},
    )


@login_required
def profile(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={
            "display_name": request.user.username,
        },
    )

    if request.method == "POST":
        form = ProfileForm(
            request.POST,
            instance=user_profile,
        )

        if form.is_valid():
            form.save()

            return redirect("users:profile")

    else:
        form = ProfileForm(
            instance=user_profile,
        )

    return render(
        request,
        "users/profile.html",
        {
            "profile": user_profile,
            "form": form,
        },
    )