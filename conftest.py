import pytest
from django.contrib.auth import get_user_model

from authors.models import Author
from conferences.models import Conference
from sections.models import Section
from talks.models import Talk

User = get_user_model()
PASSWORD = "test_password123"


@pytest.fixture
def user(db):
    """Создаёт тестового пользователя."""
    return User.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password=PASSWORD,
        name="Тестовый пользователь",
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового пользователя."""
    return User.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password=PASSWORD,
        name="Другой пользователь",
    )


@pytest.fixture
def conference(db):
    """Создаёт тестовую конференцию."""
    return Conference.objects.create(name="PyCon Test")


@pytest.fixture
def section(db, conference):
    """Создаёт тестовую секцию вместимостью 5 докладов."""
    return Section.objects.create(
        name="Тестовая секция",
        conference=conference,
        capacity=5,
    )


@pytest.fixture
def author(db, user):
    """Профиль автора первого пользователя."""
    return Author.objects.create(
        name=user.name, email=user.email, user=user
    )


@pytest.fixture
def another_author(db, another_user):
    """Профиль автора второго пользователя."""
    return Author.objects.create(
        name=another_user.name, email=another_user.email, user=another_user
    )


def _create_talk(section, author, status, time_slot="10:00"):
    return Talk.objects.create(
        section=section,
        author=author,
        title="Тестовый доклад",
        time_slot=time_slot,
        status=status,
    )


@pytest.fixture
def talk(db, section, author):
    """Активная заявка первого пользователя."""
    return _create_talk(section, author, Talk.Status.ACTIVE)


@pytest.fixture
def cancelled_talk(db, section, author):
    """Отменённая заявка первого пользователя."""
    return _create_talk(section, author, Talk.Status.CANCELLED)


@pytest.fixture
def completed_talk(db, section, author):
    """Завершённая заявка первого пользователя."""
    return _create_talk(section, author, Talk.Status.COMPLETED)


@pytest.fixture
def another_talk(db, section, another_author):
    """Активная заявка второго пользователя."""
    return _create_talk(
        section, another_author, Talk.Status.ACTIVE, time_slot="11:00"
    )


@pytest.fixture
def authenticated_client(client, user):
    """Клиент с выполненным входом первого пользователя."""
    client.force_login(user)
    return client
