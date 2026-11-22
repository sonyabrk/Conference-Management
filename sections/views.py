from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from talks.utils import find_available_sections

from .forms import SectionFilterForm, SectionForm, SlotSearchForm
from .models import Section

SORT_FIELDS = {
    "name": "name",
    "capacity": "capacity",
    "free": "free_slots",
}


def section_list(request):
    form = SectionFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    sections = Section.objects.select_related("conference").with_free_slots()
    sort, direction = "name", "asc"

    if form_valid:
        data = form.cleaned_data
        query = data["q"]
        if query:
            condition = Q(name__icontains=query)
            if query.isdigit():
                condition |= Q(capacity=int(query))
            sections = sections.filter(condition)
        if data["conference"]:
            sections = sections.filter(conference=data["conference"])
        if data["min_free"] is not None:
            sections = sections.filter(free_slots__gte=data["min_free"])
        sort = data["sort"] or "name"
        direction = data["direction"] or "asc"

    order_field = SORT_FIELDS.get(sort, "name")
    if direction == "desc":
        order_field = f"-{order_field}"
    sections = sections.order_by(order_field, "id")

    context = {
        "sections": sections,
        "form": form,
        "error": (
            "Проверьте введённые значения фильтров."
            if form.is_bound and not form_valid
            else None
        ),
    }
    return render(request, "sections/section_list.html", context)


def section_detail(request, slug):
    section = get_object_or_404(
        Section.objects.select_related("conference").with_free_slots(),
        slug=slug,
    )
    talks = section.talks.active().select_related("author")
    context = {"section": section, "talks": talks.order_by("time_slot")}
    return render(request, "sections/section_detail.html", context)


def section_available(request):
    form = SlotSearchForm(request.GET or None)
    searched = form.is_bound and form.is_valid()
    sections = []
    time_slot = ""
    if searched:
        time_slot = form.cleaned_data["time_slot"]
        sections = find_available_sections(time_slot)
    context = {
        "form": form,
        "sections": sections,
        "time_slot": time_slot,
        "searched": searched,
    }
    return render(request, "sections/available.html", context)


def section_create(request):
    if request.method == "POST":
        form = SectionForm(request.POST, request.FILES)
        if form.is_valid():
            section = form.save()
            messages.success(request, "Секция добавлена.")
            return redirect(section)
    else:
        form = SectionForm()
    return render(request, "sections/section_form.html", {"form": form})
