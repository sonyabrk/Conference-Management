from django.urls import reverse


def test_homepage_url():
    assert reverse("homepage:index") == "/"
