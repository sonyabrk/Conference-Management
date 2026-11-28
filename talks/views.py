from django.contrib import messages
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
    "author": "author__name",
    "title": "title",
}


class TalkListView(DataMixin, ListView):
    model = Talk
    template_name = "talks/talk_list.html"
    context_object_name = "talks"
    # Пустой результат фильтра — не 404, а сообщение в шаблоне.
    allow_empty = True
    title_page = "Список докладов"
    extra_context = {
        "page_description": "Просмотр и фильтрация активных заявок",
    }

    def get_queryset(self):
        """Активные заявки с учётом фильтров и сортировки."""
        self.filter_form = TalkFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        time_slot = section_id = author_id = None
        sort = "slot"

        if self.filter_valid:
            data = self.filter_form.cleaned_data
            time_slot = data.get("time_slot")
            section = data.get("section")
            author = data.get("author")
            section_id = section.pk if section else None
            author_id = author.pk if author else None
            sort = data.get("sort") or "slot"

        talks = Talk.objects.active()
        if time_slot:
            talks = talks.for_slot(time_slot)
        if section_id:
            talks = talks.filter(section_id=section_id)
        if author_id:
            talks = talks.filter(author_id=author_id)

        talks = talks.annotate(
            section_name=F("section__name"),
            section_slug=F("section__slug"),
            conference_name=F("section__conference__name"),
            author_name=F("author__name"),
        )
        sort_field = SORT_FIELDS.get(sort, "time_slot")
        return talks.order_by(sort_field, "id").values(
            "id",
            "title",
            "time_slot",
            "section_name",
            "section_slug",
            "conference_name",
            "author_id",
            "author_name",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        # Общее число записей по фильтрам (не только текущая страница).
        context["total_talks"] = context["paginator"].count
        if self.filter_form.is_bound and not self.filter_valid:
            context["error"] = "Проверьте введённые значения фильтров."
        else:
            context["error"] = None
        return context


class TalkDetailView(DataMixin, DetailView):
    model = Talk
    template_name = "talks/talk_detail.html"
    context_object_name = "talk"
    pk_url_kwarg = "talk_id"

    def get_queryset(self):
        return Talk.objects.select_related("section__conference", "author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Доклад № {self.object.pk}",
        )


class TalkCreateView(DataMixin, CreateView):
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

    def get_current_author(self):
        user = self.request.user
        if not user.is_authenticated:
            return None
        return Author.objects.filter(user=user).first()

    def form_valid(self, form):
        author = self.get_current_author()
        if author is None:
            form.add_error(
                None,
                "Для вашей учётной записи не создан профиль автора. "
                "Обратитесь к администратору.",
            )
            return self.form_invalid(form)
        if not check_talk_rules(form):
            return self.form_invalid(form)
        # Автор определяется на сервере и не приходит из формы.
        form.instance.author = author
        messages.success(self.request, "Заявка на доклад создана.")
        return super().form_valid(form)


class TalkUpdateView(DataMixin, UpdateView):
    model = Talk
    form_class = TalkForm
    template_name = "talks/talk_form.html"
    context_object_name = "talk"
    pk_url_kwarg = "talk_id"
    success_url = reverse_lazy("talks:list")
    title_page = "Редактирование заявки"

    def get_queryset(self):
        # Редактировать можно только активные заявки.
        return Talk.objects.active().select_related("author", "section")

    def form_valid(self, form):
        # Текущая заявка исключается из проверки занятости.
        if not check_talk_rules(form, self.object):
            return self.form_invalid(form)
        messages.success(self.request, "Изменения сохранены.")
        return super().form_valid(form)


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
