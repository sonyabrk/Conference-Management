import pytest
from django.urls import reverse

from authors.models import Author
from sections.models import Section
from talks.models import Talk


def new_talk_data(section, time_slot="12:00"):
    return {
        "section": section.pk,
        "title": "Новый доклад",
        "time_slot": time_slot,
    }


def test_talks_list_opens(authenticated_client):
    response = authenticated_client.get(reverse("talks:list"))

    assert response.status_code == 200


def test_talks_list_contains_user_talk(authenticated_client, talk):
    response = authenticated_client.get(reverse("talks:list"))

    items = list(response.context["talks"])
    assert len(items) == 1
    assert items[0]["id"] == talk.pk
    assert items[0]["title"] == talk.title
    assert items[0]["time_slot"] == "10:00"
    assert items[0]["section_name"] == talk.section.name
    assert items[0]["conference_name"] == talk.section.conference.name


def test_talks_list_filters_by_time_slot(authenticated_client, talk, author):
    other = Talk.objects.create(
        section=talk.section,
        author=author,
        title="Другой",
        time_slot="11:00",
    )

    response = authenticated_client.get(
        reverse("talks:list"), {"time_slot": "11:00"}
    )

    ids = [item["id"] for item in response.context["talks"]]
    assert ids == [other.pk]


def test_invalid_filter_does_not_break_list(authenticated_client):
    response = authenticated_client.get(reverse("talks:list"), {"sort": "x"})

    assert response.status_code == 200
    assert response.context["error"]


def test_talks_list_pagination(authenticated_client, conference, author):
    big = Section.objects.create(
        name="Большая", conference=conference, capacity=20
    )
    for i in range(7):
        Talk.objects.create(
            section=big,
            author=author,
            title=f"Доклад {i}",
            time_slot=f"{8 + i:02d}:00",
        )
    url = reverse("talks:list")

    first = authenticated_client.get(url)
    second = authenticated_client.get(url, {"page": 2})

    assert len(first.context["talks"]) == 5
    assert first.context["total_talks"] == 7
    assert first.context["is_paginated"]
    assert len(second.context["talks"]) == 2
    assert authenticated_client.get(url, {"page": 99}).status_code == 404


def test_titles_come_from_mixin(authenticated_client, talk):
    listing = authenticated_client.get(reverse("talks:list"))
    detail = authenticated_client.get(
        reverse("talks:detail", kwargs={"talk_id": talk.pk})
    )

    assert listing.context["title"] == "Мои доклады"
    assert detail.context["title"] == f"Доклад № {talk.pk}"


def test_talk_detail_opens(authenticated_client, talk):
    response = authenticated_client.get(
        reverse("talks:detail", kwargs={"talk_id": talk.pk})
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert response.context["talk"] == talk
    assert talk.section.name in content
    assert talk.section.conference.name in content


def test_missing_talk_returns_404(authenticated_client):
    response = authenticated_client.get(
        reverse("talks:detail", kwargs={"talk_id": 9999})
    )

    assert response.status_code == 404


def test_create_talk_assigns_current_author(
    authenticated_client, section, author
):
    response = authenticated_client.post(
        reverse("talks:create"), new_talk_data(section)
    )

    assert response.status_code == 302
    assert Talk.objects.get(title="Новый доклад").author == author


def test_create_makes_profile_for_user_without_author(
    client, another_user, section
):
    client.force_login(another_user)

    client.post(reverse("talks:create"), new_talk_data(section))

    assert Author.objects.filter(user=another_user).exists()
    assert Talk.objects.get().author.user == another_user


def test_create_on_busy_slot_is_rejected(authenticated_client, talk):
    response = authenticated_client.post(
        reverse("talks:create"), new_talk_data(talk.section, "10:00")
    )

    assert response.status_code == 200
    assert response.context["form"].non_field_errors()
    assert Talk.objects.count() == 1


def test_update_talk_changes_existing_record(authenticated_client, talk):
    response = authenticated_client.post(
        reverse("talks:update", kwargs={"talk_id": talk.pk}),
        {
            "section": talk.section.pk,
            "title": "Изменённое название",
            "time_slot": "12:30",
        },
    )

    talk.refresh_from_db()
    assert response.status_code == 302
    assert talk.title == "Изменённое название"
    assert talk.time_slot == "12:30"
    assert talk.author.user.username == "test_user"
    assert Talk.objects.count() == 1


def test_update_page_uses_current_talk(authenticated_client, talk):
    response = authenticated_client.get(
        reverse("talks:update", kwargs={"talk_id": talk.pk})
    )

    assert response.status_code == 200
    assert response.context["form"].instance == talk


def test_cancelled_talk_cannot_be_edited(authenticated_client, cancelled_talk):
    response = authenticated_client.get(
        reverse("talks:update", kwargs={"talk_id": cancelled_talk.pk})
    )

    assert response.status_code == 404


def test_post_cancels_active_talk(authenticated_client, talk):
    response = authenticated_client.post(
        reverse("talks:cancel", kwargs={"talk_id": talk.pk})
    )

    talk.refresh_from_db()
    assert response.status_code == 302
    assert talk.status == Talk.Status.CANCELLED


def test_get_does_not_cancel_talk(authenticated_client, talk):
    response = authenticated_client.get(
        reverse("talks:cancel", kwargs={"talk_id": talk.pk})
    )

    talk.refresh_from_db()
    assert response.status_code == 405
    assert talk.status == Talk.Status.ACTIVE


@pytest.mark.parametrize(
    "fixture_name", ["cancelled_talk", "completed_talk"]
)
def test_inactive_talk_cannot_be_cancelled_again(
    authenticated_client, request, fixture_name
):
    inactive = request.getfixturevalue(fixture_name)
    status_before = inactive.status

    response = authenticated_client.post(
        reverse("talks:cancel", kwargs={"talk_id": inactive.pk})
    )

    inactive.refresh_from_db()
    assert response.status_code == 404
    assert inactive.status == status_before
