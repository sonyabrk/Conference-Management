from django.urls import resolve, reverse


def test_sections_urls():
    assert reverse("sections:list") == "/sections/"
    assert reverse("sections:create") == "/sections/create/"
    assert reverse("sections:available") == "/sections/available/"
    assert (
        reverse("sections:detail", kwargs={"slug": "bekend-1"})
        == "/sections/bekend-1/"
    )


def test_available_is_not_captured_by_slug_route():
    assert resolve("/sections/available/").url_name == "available"
