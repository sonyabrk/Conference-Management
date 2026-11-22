from django.urls import path

from . import views

app_name = "conferences"

urlpatterns = [
    path("", views.conference_list, name="list"),
    path("create/", views.conference_create, name="create"),
    path(
        "<int:conference_id>/",
        views.conference_detail,
        name="detail",
    ),
]
