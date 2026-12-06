from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from authors.models import Author
from confmanager.utils import DataMixin
from sections.models import Section

from .forms import TalkFilterForm, TalkForm
from .models import Talk
from .utils import check_talk_rules

SORT_FIELDS = {
    "slot": "time_slot",
    "section": "section__name",
    "title": "title",
}


class TalkListView(LoginRequiredMixin, DataMixin, ListView):
    model = Talk
    template_name = "talks/talk_list.html"
    context_object_name = "talks"
    allow_empty = True
    title_page = "Мои доклады"
    extra_context = {
        "page_description": "Ваши активные заявки на доклады",
    }

    def get_queryset(self):
        self.filter_form = TalkFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        time_slot = section_id = None
        sort = "slot"

        if self.filter_valid:
            data = self.filter_form.cleaned_data
            time_slot = data.get("time_slot")
            section = data.get("section")
            section_id = section.pk if section else None
            sort = data.get("sort") or "slot"

        talks = Talk.objects.active().filter(
            author__user=self.request.user
        )
        if time_slot:
            talks = talks.for_slot(time_slot)
        if section_id:
            talks = talks.filter(section_id=section_id)

        talks = talks.annotate(
            section_name=F("section__name"),
            section_slug=F("section__slug"),
            conference_name=F("section__conference__name"),
        )
        sort_field = SORT_FIELDS.get(sort, "time_slot")
        return talks.order_by(sort_field, "id").values(
            "id",
            "title",
            "time_slot",
            "section_name",
            "section_slug",
            "conference_name",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["total_talks"] = context["paginator"].count
        if self.filter_form.is_bound and not self.filter_valid:
            context["error"] = "Проверьте введённые значения фильтров."
        else:
            context["error"] = None
        return context


class TalkDetailView(LoginRequiredMixin, DataMixin, DetailView):
    model = Talk
    template_name = "talks/talk_detail.html"
    context_object_name = "talk"
    pk_url_kwarg = "talk_id"

    def get_queryset(self):
        return Talk.objects.filter(
            author__user=self.request.user
        ).select_related("section__conference", "author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Доклад № {self.object.pk}",
        )


class TalkCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Talk
    form_class = TalkForm
    template_name = "talks/talk_form.html"
    context_object_name = "talk"
    success_url = reverse_lazy("talks:list")
    title_page = "Подача заявки на доклад"

    def get_initial(self):
        initial = super().get_initial()
        section_id = self.request.GET.get("section", "")
        if section_id.isdigit():
            initial["section"] = int(section_id)
        return initial

    def form_valid(self, form):
        form.instance.author = Author.objects.for_user(self.request.user)
        if not check_talk_rules(form):
            return self.form_invalid(form)
        messages.success(self.request, "Заявка на доклад создана.")
        return super().form_valid(form)


class TalkUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Talk
    form_class = TalkForm
    template_name = "talks/talk_form.html"
    context_object_name = "talk"
    pk_url_kwarg = "talk_id"
    success_url = reverse_lazy("talks:list")
    title_page = "Редактирование заявки"

    def get_queryset(self):
        return Talk.objects.active().filter(
            author__user=self.request.user
        ).select_related("author", "section")

    def form_valid(self, form):
        if not check_talk_rules(form, self.object):
            return self.form_invalid(form)
        messages.success(self.request, "Изменения сохранены.")
        return super().form_valid(form)


@login_required
@require_POST
def talk_cancel(request, talk_id):
    talk = get_object_or_404(
        Talk.objects.active(),
        pk=talk_id,
        author__user=request.user,
    )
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
