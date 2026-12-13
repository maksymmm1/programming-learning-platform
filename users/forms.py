from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from users.models import UserProfile


class RegistrationForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]


class ProfileForm(forms.ModelForm):

    class Meta:
        model = UserProfile
        fields = [
            "bio",
        ]

        widgets = {
            "bio": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Tell us a little about yourself...",
                }
            ),
        }