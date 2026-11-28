from django.urls import path

from . import views

app_name = "talks"

urlpatterns = [
    path("", views.TalkListView.as_view(), name="list"),
    path("create/", views.TalkCreateView.as_view(), name="create"),
    path("statistics/", views.talk_statistics, name="statistics"),
    path("<int:talk_id>/", views.TalkDetailView.as_view(), name="detail"),
    path(
        "<int:talk_id>/edit/",
        views.TalkUpdateView.as_view(),
        name="update",
    ),
    path("<int:talk_id>/cancel/", views.talk_cancel, name="cancel"),
]
