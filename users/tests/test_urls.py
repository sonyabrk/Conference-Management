import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    "name, path",
    [
        ("users:login", "/users/login/"),
        ("users:logout", "/users/logout/"),
        ("users:register", "/users/register/"),
        ("users:register_done", "/users/register-done/"),
        ("users:profile", "/users/profile/"),
        ("users:password_change", "/users/password-change/"),
        ("users:password_reset", "/users/password-reset/"),
    ],
)
def test_users_urls(name, path):
    assert reverse(name) == path
