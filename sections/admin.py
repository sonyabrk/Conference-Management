from django.contrib import admin
from django.utils.html import format_html

from talks.models import Talk

from .models import Section


class TalkInline(admin.TabularInline):
    model = Talk
    fields = ("title", "author", "time_slot", "status")
    extra = 0
    can_delete = False
    autocomplete_fields = ("author",)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "conference", "capacity", "is_large",
        "active_talks_count", "site_link",
    )
    list_display_links = ("name",)
    list_editable = ("capacity",)
    list_filter = ("conference", "is_large")
    search_fields = ("name", "conference__name")
    ordering = ("name",)
    list_per_page = 20
    list_select_related = ("conference",)
    readonly_fields = ("slug", "is_large")
    inlines = [TalkInline]
    view_on_site = True

    def get_queryset(self, request):
        return super().get_queryset(request).with_talk_counts()

    @admin.display(
        description="Активных докладов", ordering="active_talks"
    )
    def active_talks_count(self, obj):
        return obj.active_talks

    @admin.display(description="Страница на сайте")
    def site_link(self, obj):
        return format_html(
            '<a href="{}" target="_blank">Открыть</a>',
            obj.get_absolute_url(),
        )
