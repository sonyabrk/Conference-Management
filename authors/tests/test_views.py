from django.urls import reverse

from authors.models import Author


def test_authors_list_opens(client, author, talk):
    response = client.get(reverse("authors:list"))

    authors = list(response.context["authors"])
    assert response.status_code == 200
    assert authors[0].active_talks == 1


def test_author_detail_shows_only_active_talks(
    client, author, talk, cancelled_talk
):
    response = client.get(
        reverse("authors:detail", kwargs={"author_id": author.pk})
    )

    assert response.status_code == 200
    assert talk in response.context["talks"]
    assert cancelled_talk not in response.context["talks"]


def test_anonymous_cannot_create_author(client, db):
    response = client.get(reverse("authors:create"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_authenticated_user_creates_author(authenticated_client):
    response = authenticated_client.post(
        reverse("authors:create"), {"name": "Сидоров С.С."}
    )

    assert response.status_code == 302
    assert Author.objects.filter(name="Сидоров С.С.").exists()
