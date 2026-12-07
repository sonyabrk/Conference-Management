from django.urls import reverse


def test_conferences_urls():
    assert reverse("conferences:list") == "/conferences/"
    assert reverse("conferences:create") == "/conferences/create/"
    assert (
        reverse("conferences:detail", kwargs={"conference_id": 5})
        == "/conferences/5/"
    )
