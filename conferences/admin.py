from django.contrib import admin
from django.db.models import Count

from sections.models import Section

from .models import Conference


class SectionInline(admin.TabularInline):
    model = Section
    fields = ("name", "capacity")
    extra = 0
    show_change_link = True


@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "sections_count")
    list_display_links = ("name",)
    search_fields = ("name",)
    ordering = ("name",)
    list_per_page = 20
    inlines = [SectionInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            sections_total=Count("sections"),
        )

    @admin.display(description="Секций", ordering="sections_total")
    def sections_count(self, obj):
        return obj.sections_total
