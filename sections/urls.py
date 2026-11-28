from django.urls import path

from . import views

app_name = "sections"

urlpatterns = [
    path("", views.section_list, name="list"),
    path("create/", views.section_create, name="create"),
    path("available/", views.section_available, name="available"),
    path("<slug:slug>/", views.SectionDetailView.as_view(), name="detail"),
]
