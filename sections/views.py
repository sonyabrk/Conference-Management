from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.generic import DetailView
from django.contrib.auth.decorators import login_required

from confmanager.utils import DataMixin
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


class SectionDetailView(DataMixin, DetailView):
    model = Section
    template_name = "sections/section_detail.html"
    context_object_name = "section"
    # Поиск объекта по slug, а не по первичному ключу.
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Section.objects.select_related("conference").with_free_slots()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        talks = (
            self.object.talks.active()
            .select_related("author")
            .order_by("time_slot")
        )
        return self.get_mixin_context(
            context,
            talks=talks,
            title=f"Секция: {self.object.name}",
        )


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


@login_required
def section_create(request):
    if request.method == "POST":
        form = SectionForm(request.POST, request.FILES)
        if form.is_valid():
            section = form.save()
            messages.success(request, "Секция добавлена.")
            return redirect(section)
    else:
        initial = {}
        conference_id = request.GET.get("conference", "")
        if conference_id.isdigit():
            initial["conference"] = int(conference_id)
        form = SectionForm(initial=initial)
    return render(request, "sections/section_form.html", {"form": form})
