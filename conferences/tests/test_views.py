from django.urls import reverse

from conferences.models import Conference


def test_conference_list_contains_conference(client, section):
    response = client.get(reverse("conferences:list"))

    conferences = list(response.context["conferences"])
    assert response.status_code == 200
    assert len(conferences) == 1
    assert conferences[0].sections_count == 1


def test_conference_detail_shows_sections(client, conference, section):
    response = client.get(
        reverse("conferences:detail", kwargs={"conference_id": conference.pk})
    )

    assert response.status_code == 200
    assert response.context["conference"] == conference
    assert section in response.context["sections"]


def test_missing_conference_returns_404(client, db):
    response = client.get(
        reverse("conferences:detail", kwargs={"conference_id": 9999})
    )

    assert response.status_code == 404


def test_anonymous_cannot_create_conference(client, db):
    response = client.get(reverse("conferences:create"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_authenticated_user_creates_conference(authenticated_client):
    response = authenticated_client.post(
        reverse("conferences:create"), {"name": "Новая конференция"}
    )

    assert response.status_code == 302
    assert Conference.objects.filter(name="Новая конференция").exists()
