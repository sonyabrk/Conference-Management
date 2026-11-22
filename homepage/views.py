from django.shortcuts import render

from authors.models import Author
from conferences.models import Conference
from talks.models import Talk


def index(request):
    context = {
        "conferences_count": Conference.objects.count(),
        "authors_count": Author.objects.count(),
        "active_talks_count": Talk.objects.active().count(),
    }
    return render(request, "homepage/index.html", context)


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
