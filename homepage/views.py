from django.shortcuts import render
from django.views.generic import TemplateView

from authors.models import Author
from conferences.models import Conference
from talks.models import Talk


class HomePageView(TemplateView):
    template_name = "homepage/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["conferences_count"] = Conference.objects.count()
        context["authors_count"] = Author.objects.count()
        context["active_talks_count"] = Talk.objects.active().count()
        return context


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
