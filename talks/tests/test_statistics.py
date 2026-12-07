from django.urls import reverse


def test_statistics_page_opens_for_authenticated_user(authenticated_client):
    response = authenticated_client.get(reverse("talks:statistics"))

    assert response.status_code == 200


def test_statistics_counts_talks_by_status(
    client, talk, cancelled_talk, completed_talk
):
    response = client.get(reverse("talks:statistics"))

    assert response.context["totals"] == {
        "total": 3,
        "active": 1,
        "cancelled": 1,
        "completed": 1,
    }


def test_statistics_per_section_and_author(client, section, author, talk):
    response = client.get(reverse("talks:statistics"))

    section_row = list(response.context["sections_stats"])[0]
    author_row = list(response.context["authors_stats"])[0]
    assert section_row["active_talks"] == 1
    assert section_row["free_slots"] == section.capacity - 1
    assert author_row["author_name"] == author.name
    assert author_row["active_talks"] == 1
