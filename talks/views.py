from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from authors.models import Author
from sections.models import Section

from .forms import TalkFilterForm, TalkForm
from .models import Talk
from .utils import check_talk_rules

TALKS_PER_PAGE = 5
SORT_FIELDS = {
    "slot": "time_slot",
    "section": "section__name",
    "author": "author__name",
    "title": "title",
}


def talk_list(request):
    form = TalkFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    time_slot = section_id = author_id = None
    sort = "slot"

    if form_valid:
        data = form.cleaned_data
        time_slot = data.get("time_slot")
        section = data.get("section")
        author = data.get("author")
        section_id = section.pk if section else None
        author_id = author.pk if author else None
        sort = data.get("sort") or "slot"

    talks_data = Talk.objects.active()
    if time_slot:
        talks_data = talks_data.for_slot(time_slot)
    if section_id:
        talks_data = talks_data.filter(section_id=section_id)
    if author_id:
        talks_data = talks_data.filter(author_id=author_id)

    talks_data = talks_data.annotate(
        section_name=F("section__name"),
        section_slug=F("section__slug"),
        conference_name=F("section__conference__name"),
        author_name=F("author__name"),
    )
    sort_field = SORT_FIELDS.get(sort, "time_slot")
    talks_data = talks_data.order_by(sort_field, "id").values(
        "id",
        "title",
        "time_slot",
        "section_name",
        "section_slug",
        "conference_name",
        "author_id",
        "author_name",
    )

    paginator = Paginator(talks_data, TALKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "talks": page_obj,
        "page_obj": page_obj,
        "form": form,
        "error": (
            "Проверьте введённые значения фильтров."
            if form.is_bound and not form_valid
            else None
        ),
    }
    return render(request, "talks/talk_list.html", context)


def talk_detail(request, talk_id):
    talk = get_object_or_404(
        Talk.objects.select_related("section__conference", "author"),
        pk=talk_id,
    )
    return render(request, "talks/talk_detail.html", {"talk": talk})


def talk_create(request):
    if request.method == "POST":
        form = TalkForm(request.POST)
        if form.is_valid() and check_talk_rules(form):
            form.save()
            messages.success(request, "Заявка на доклад создана.")
            return redirect("talks:list")
    else:
        initial = {}
        section_id = request.GET.get("section", "")
        if section_id.isdigit():
            initial["section"] = int(section_id)
        form = TalkForm(initial=initial)
    return render(request, "talks/talk_form.html", {"form": form})


def talk_update(request, talk_id):
    talk = get_object_or_404(Talk.objects.active(), pk=talk_id)
    if request.method == "POST":
        form = TalkForm(request.POST, instance=talk)
        if form.is_valid() and check_talk_rules(form, talk):
            form.save()
            messages.success(request, "Изменения сохранены.")
            return redirect("talks:list")
    else:
        form = TalkForm(instance=talk)
    context = {"form": form, "talk": talk}
    return render(request, "talks/talk_form.html", context)


@require_POST
def talk_cancel(request, talk_id):
    talk = get_object_or_404(Talk.objects.active(), pk=talk_id)
    talk.cancel()
    messages.success(request, "Заявка отменена.")
    return redirect("talks:list")


def talk_statistics(request):
    totals = Talk.objects.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status=Talk.Status.ACTIVE)),
        cancelled=Count("id", filter=Q(status=Talk.Status.CANCELLED)),
        completed=Count("id", filter=Q(status=Talk.Status.COMPLETED)),
    )
    sections_stats = (
        Section.objects.with_free_slots()
        .annotate(
            section_name=F("name"),
            conference_name=F("conference__name"),
        )
        .values(
            "section_name",
            "conference_name",
            "capacity",
            "active_talks",
            "free_slots",
        )
        .order_by("-active_talks", "section_name")
    )
    authors_stats = (
        Author.objects.with_talk_counts()
        .annotate(author_name=F("name"))
        .values("id", "author_name", "active_talks")
        .order_by("-active_talks", "author_name")
    )
    context = {
        "totals": totals,
        "sections_stats": sections_stats,
        "authors_stats": authors_stats,
    }
    return render(request, "talks/statistics.html", context)
