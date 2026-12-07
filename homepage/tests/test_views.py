from django.urls import reverse


def test_homepage_opens(client, db):
    response = client.get(reverse("homepage:index"))

    assert response.status_code == 200


def test_homepage_uses_correct_template(client, db):
    response = client.get(reverse("homepage:index"))

    assert "homepage/index.html" in [t.name for t in response.templates]


def test_homepage_context_counts(client, talk, another_author):
    response = client.get(reverse("homepage:index"))

    assert response.context["conferences_count"] == 1
    assert response.context["authors_count"] == 2
    assert response.context["active_talks_count"] == 1


def test_unknown_url_uses_custom_404(client, db):
    response = client.get("/no-such-page/")

    assert response.status_code == 404
    assert "404.html" in [t.name for t in response.templates]
