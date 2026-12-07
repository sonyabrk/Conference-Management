from django.contrib.auth import get_user_model

User = get_user_model()


def test_user_creation(user):
    assert user.pk is not None
    assert user.username == "test_user"
    assert user.email == "test_user@example.com"
    assert user.name == "Тестовый пользователь"


def test_user_password_is_hashed(user):
    assert user.password != "test_password123"
    assert user.check_password("test_password123")
    assert not user.check_password("wrong_password")


def test_user_str_returns_name(user):
    assert str(user) == user.name


def test_user_str_falls_back_to_username(db):
    nameless = User.objects.create_user(username="nameless", password="x")

    assert str(nameless) == "nameless"


def test_required_fields():
    assert User.REQUIRED_FIELDS == ["email", "name"]


def test_create_superuser_has_staff_flags(db):
    admin = User.objects.create_superuser(
        username="boss",
        email="boss@example.com",
        password="test_password123",
        name="Босс",
    )

    assert admin.is_staff
    assert admin.is_superuser
