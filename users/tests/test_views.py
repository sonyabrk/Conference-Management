from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from authors.models import Author

User = get_user_model()


def test_login_page_opens(client, db):
    response = client.get(reverse("users:login"))

    assert response.status_code == 200


def test_user_can_login(client, user):
    response = client.post(
        reverse("users:login"),
        {"username": user.username, "password": "test_password123"},
    )

    assert response.status_code == 302
    assert response.url == reverse("homepage:index")
    assert response.wsgi_request.user.is_authenticated


def test_user_cannot_login_with_wrong_password(client, user):
    response = client.post(
        reverse("users:login"),
        {"username": user.username, "password": "wrong_password"},
    )

    assert response.status_code == 200
    assert not response.wsgi_request.user.is_authenticated
    assert response.context["form"].non_field_errors()


def test_user_can_logout_by_post(authenticated_client):
    response = authenticated_client.post(reverse("users:logout"))

    assert response.status_code == 302
    assert not response.wsgi_request.user.is_authenticated


def test_logout_by_get_is_not_allowed(authenticated_client):
    response = authenticated_client.get(reverse("users:logout"))

    assert response.status_code == 405


def test_register_page_opens(client, db):
    response = client.get(reverse("users:register"))

    assert response.status_code == 200


def test_register_creates_user_and_author(client, db):
    response = client.post(
        reverse("users:register"),
        {
            "username": "new_user",
            "name": "Новый пользователь",
            "email": "new_user@example.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        },
    )

    created = User.objects.get(username="new_user")
    assert response.status_code == 302
    assert response.url == reverse("users:register_done")
    assert created.password != "StrongPassword123!"
    assert Author.objects.filter(user=created).exists()


def test_register_done_page_opens(client, db):
    response = client.get(reverse("users:register_done"))

    assert response.status_code == 200


def test_profile_page_opens_for_current_user(authenticated_client, user):
    response = authenticated_client.get(reverse("users:profile"))

    assert response.status_code == 200
    assert response.context["form"].instance == user


def test_user_can_update_profile(authenticated_client, user, author):
    response = authenticated_client.post(
        reverse("users:profile"),
        {"name": "Обновлённое имя", "email": "updated@example.com"},
    )

    user.refresh_from_db()
    author.refresh_from_db()
    assert response.status_code == 302
    assert user.name == "Обновлённое имя"
    assert user.email == "updated@example.com"
    assert user.username == "test_user"
    assert author.name == "Обновлённое имя"


def test_profile_cannot_change_username(authenticated_client, user):
    authenticated_client.post(
        reverse("users:profile"),
        {"name": "Имя", "email": user.email, "username": "hacker"},
    )

    user.refresh_from_db()
    assert user.username == "test_user"


def test_anonymous_is_redirected_from_profile(client, db):
    response = client.get(reverse("users:profile"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_password_change_requires_login(client, db):
    response = client.get(reverse("users:password_change"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_user_can_change_password(authenticated_client, user):
    response = authenticated_client.post(
        reverse("users:password_change"),
        {
            "old_password": "test_password123",
            "new_password1": "NewStrongPass456!",
            "new_password2": "NewStrongPass456!",
        },
    )

    user.refresh_from_db()
    assert response.status_code == 302
    assert user.check_password("NewStrongPass456!")


def test_password_reset_sends_email(client, user, mailoutbox):
    response = client.post(
        reverse("users:password_reset"), {"email": user.email}
    )

    assert response.status_code == 302
    assert len(mailoutbox) == 1
    assert "password-reset" in mailoutbox[0].body


def test_password_reset_does_not_reveal_unknown_email(
    client, db, mailoutbox
):
    response = client.post(
        reverse("users:password_reset"), {"email": "nobody@example.com"}
    )

    assert response.status_code == 302
    assert len(mailoutbox) == 0


def test_password_reset_confirm_sets_new_password(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    url = reverse(
        "users:password_reset_confirm",
        kwargs={"uidb64": uid, "token": token},
    )

    response = client.get(url, follow=True)
    assert response.status_code == 200
    assert response.context["validlink"]

    set_url = response.redirect_chain[-1][0]
    response = client.post(
        set_url,
        {
            "new_password1": "BrandNewPass789!",
            "new_password2": "BrandNewPass789!",
        },
    )

    user.refresh_from_db()
    assert response.status_code == 302
    assert user.check_password("BrandNewPass789!")


def test_password_reset_confirm_rejects_bad_token(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    url = reverse(
        "users:password_reset_confirm",
        kwargs={"uidb64": uid, "token": "bad-token"},
    )

    response = client.get(url)

    assert response.status_code == 200
    assert not response.context["validlink"]


def test_manager_flag_depends_on_permission(authenticated_client, user):
    url = reverse("homepage:index")
    assert not authenticated_client.get(url).context["is_manager"]

    user.user_permissions.add(Permission.objects.get(codename="change_talk"))

    assert authenticated_client.get(url).context["is_manager"]
