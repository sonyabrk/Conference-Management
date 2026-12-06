from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from authors.models import Author

User = get_user_model()
PASSWORD = "Str0ng-pass-123"


class RegistrationTests(TestCase):
    data = {
        "username": "newuser",
        "name": "Новый Автор",
        "email": "new@example.com",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }

    def test_register_creates_user_and_author(self):
        response = self.client.post(reverse("users:register"), self.data)
        self.assertRedirects(response, reverse("users:register_done"))
        user = User.objects.get(username="newuser")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertTrue(
            Author.objects.filter(user=user, name="Новый Автор").exists()
        )

    def test_duplicate_username_is_rejected(self):
        User.objects.create_user("newuser", "a@example.com", PASSWORD)
        response = self.client.post(reverse("users:register"), self.data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("username", response.context["form"].errors)

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user("other", "new@example.com", PASSWORD)
        response = self.client.post(reverse("users:register"), self.data)
        self.assertIn("email", response.context["form"].errors)

    def test_password_mismatch_is_rejected(self):
        data = {**self.data, "password2": "another-pass-456"}
        response = self.client.post(reverse("users:register"), data)
        self.assertIn("password2", response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="newuser").exists())


class LoginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            "ivanov", "ivanov@example.com", PASSWORD, name="Иванов"
        )

    def test_login_and_logout(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "ivanov", "password": PASSWORD},
        )
        self.assertRedirects(response, reverse("homepage:index"))
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, reverse("homepage:index"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_wrong_password_shows_error(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "ivanov", "password": "wrong"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].non_field_errors())


class ProfileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            "ivanov", "ivanov@example.com", PASSWORD, name="Иванов"
        )
        cls.author = Author.objects.for_user(cls.user)

    def test_profile_requires_login(self):
        url = reverse("users:profile")
        response = self.client.get(url)
        self.assertRedirects(
            response, f"{reverse('users:login')}?next={url}"
        )

    def test_profile_update_syncs_author_and_keeps_username(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("users:profile"),
            {
                "name": "Иванов И.И.",
                "email": "new@example.com",
                "username": "hacker",
            },
        )
        self.assertRedirects(response, reverse("users:profile"))
        self.user.refresh_from_db()
        self.author.refresh_from_db()
        self.assertEqual(self.user.name, "Иванов И.И.")
        self.assertEqual(self.author.name, "Иванов И.И.")
        self.assertEqual(self.user.username, "ivanov")


class PasswordResetTests(TestCase):
    def test_reset_sends_email(self):
        User.objects.create_user(
            "ivanov", "ivanov@example.com", PASSWORD, name="Иванов"
        )
        response = self.client.post(
            reverse("users:password_reset"),
            {"email": "ivanov@example.com"},
        )
        self.assertRedirects(response, reverse("users:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("password-reset", mail.outbox[0].body)

    def test_unknown_email_sends_nothing(self):
        self.client.post(
            reverse("users:password_reset"), {"email": "no@example.com"}
        )
        self.assertEqual(len(mail.outbox), 0)


class ManagerContextTests(TestCase):
    def test_is_manager_depends_on_permission(self):
        user = User.objects.create_user(
            "boss", "boss@example.com", PASSWORD, name="Босс"
        )
        self.client.force_login(user)
        response = self.client.get(reverse("homepage:index"))
        self.assertFalse(response.context["is_manager"])
        user.user_permissions.add(
            Permission.objects.get(codename="change_talk")
        )
        response = self.client.get(reverse("homepage:index"))
        self.assertTrue(response.context["is_manager"])
