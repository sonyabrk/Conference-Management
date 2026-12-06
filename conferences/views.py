from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required

from .forms import ConferenceForm
from .models import Conference


def conference_list(request):
    conferences = Conference.objects.annotate(
        sections_count=Count("sections"),
    ).order_by("name")
    return render(
        request,
        "conferences/conference_list.html",
        {"conferences": conferences},
    )


def conference_detail(request, conference_id):
    conference = get_object_or_404(Conference, pk=conference_id)
    sections = (
        conference.sections.select_related("conference")
        .with_free_slots()
        .order_by("name")
    )
    context = {"conference": conference, "sections": sections}
    return render(request, "conferences/conference_detail.html", context)


@login_required
def conference_create(request):
    if request.method == "POST":
        form = ConferenceForm(request.POST)
        if form.is_valid():
            conference = form.save()
            messages.success(request, "Конференция добавлена.")
            return redirect(conference)
    else:
        form = ConferenceForm()
    return render(
        request,
        "conferences/conference_form.html",
        {"form": form},
    )
