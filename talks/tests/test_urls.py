from django.urls import resolve, reverse

from talks.views import TalkDetailView, TalkListView


def test_talks_urls():
    assert reverse("talks:list") == "/talks/"
    assert reverse("talks:create") == "/talks/create/"
    assert reverse("talks:statistics") == "/talks/statistics/"
    assert reverse("talks:detail", kwargs={"talk_id": 7}) == "/talks/7/"
    assert reverse("talks:update", kwargs={"talk_id": 7}) == "/talks/7/edit/"
    assert reverse("talks:cancel", kwargs={"talk_id": 7}) == "/talks/7/cancel/"


def test_talk_routes_use_class_based_views():
    assert resolve("/talks/").func.view_class is TalkListView
    assert resolve("/talks/7/").func.view_class is TalkDetailView
