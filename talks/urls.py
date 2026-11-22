from django.urls import path

from . import views

app_name = "talks"

urlpatterns = [
    path("", views.talk_list, name="list"),
    path("create/", views.talk_create, name="create"),
    path("statistics/", views.talk_statistics, name="statistics"),
    path("<int:talk_id>/", views.talk_detail, name="detail"),
    path("<int:talk_id>/edit/", views.talk_update, name="update"),
    path("<int:talk_id>/cancel/", views.talk_cancel, name="cancel"),
]
