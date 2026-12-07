import pytest
from django.urls import reverse

from talks.models import Talk


@pytest.mark.parametrize("url_name", ["talks:list", "talks:create"])
def test_anonymous_is_redirected_from_pages(client, db, url_name):
    response = client.get(reverse(url_name))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


@pytest.mark.parametrize("url_name", ["talks:detail", "talks:update"])
def test_anonymous_is_redirected_from_talk_pages(client, talk, url_name):
    response = client.get(reverse(url_name, kwargs={"talk_id": talk.pk}))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_anonymous_cannot_cancel_talk(client, talk):
    response = client.post(reverse("talks:cancel", kwargs={"talk_id": talk.pk}))

    talk.refresh_from_db()
    assert response.status_code == 302
    assert response.url.startswith("/users/login/")
    assert talk.status == Talk.Status.ACTIVE


def test_user_sees_only_own_talks(authenticated_client, talk, another_talk):
    response = authenticated_client.get(reverse("talks:list"))

    ids = [item["id"] for item in response.context["talks"]]
    assert talk.pk in ids
    assert another_talk.pk not in ids


@pytest.mark.parametrize("url_name", ["talks:detail", "talks:update"])
def test_user_cannot_open_foreign_talk(
    authenticated_client, another_talk, url_name
):
    response = authenticated_client.get(
        reverse(url_name, kwargs={"talk_id": another_talk.pk})
    )

    assert response.status_code == 404


def test_user_cannot_edit_foreign_talk_by_post(
    authenticated_client, another_talk
):
    response = authenticated_client.post(
        reverse("talks:update", kwargs={"talk_id": another_talk.pk}),
        {
            "section": another_talk.section.pk,
            "title": "Взлом",
            "time_slot": "15:00",
        },
    )

    another_talk.refresh_from_db()
    assert response.status_code == 404
    assert another_talk.title != "Взлом"
    assert another_talk.time_slot == "11:00"


def test_user_cannot_cancel_foreign_talk(authenticated_client, another_talk):
    response = authenticated_client.post(
        reverse("talks:cancel", kwargs={"talk_id": another_talk.pk})
    )

    another_talk.refresh_from_db()
    assert response.status_code == 404
    assert another_talk.status == Talk.Status.ACTIVE
