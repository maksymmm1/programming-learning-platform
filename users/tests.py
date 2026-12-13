
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from users.models import UserProfile


User = get_user_model()


class AuthenticationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="StrongPassword123!",
        )

    def test_user_registration(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertRedirects(
            response,
            reverse("users:profile"),
        )

        new_user = User.objects.get(username="newuser")

        self.assertTrue(
            UserProfile.objects.filter(user=new_user).exists()
        )

        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            new_user.id,
        )

    def test_user_login(self):
        response = self.client.post(
            reverse("users:login"),
            {
                "username": "testuser",
                "password": "StrongPassword123!",
            },
        )

        self.assertRedirects(
            response,
            reverse("users:profile"),
        )

    def test_user_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("users:logout"),
        )

        self.assertRedirects(
            response,
            reverse("users:login"),
        )

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_requires_authentication(self):
        response = self.client.get(
            reverse("users:profile"),
        )

        self.assertRedirects(
            response,
            f"{reverse('users:login')}?next={reverse('users:profile')}",
        )

    def test_authenticated_user_can_view_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("users:profile"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "users/profile.html")
        self.assertContains(response, "testuser")


class RegistrationValidationTests(TestCase):

    def test_registration_rejects_duplicate_username(self):
        User.objects.create_user(
            username="existinguser",
            password="testpassword123",
        )

        response = self.client.post(
            reverse("users:register"),
            {
                "username": "existinguser",
                "email": "new@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            User.objects.filter(username="existinguser").count(),
            1,
        )

    def test_registration_rejects_invalid_email(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "invalid-email",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "123",
                "password2": "123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_registration_rejects_password_mismatch(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "StrongPassword123!",
                "password2": "DifferentPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_authenticated_user_is_redirected_from_registration(self):
        user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse("users:register")
        )

        self.assertRedirects(
            response,
            reverse("users:profile"),
        )
