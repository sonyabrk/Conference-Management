from django.contrib import admin

from talks.models import Talk

from .models import Author


class TalkInline(admin.TabularInline):
    model = Talk
    fields = ("section", "title", "time_slot", "status")
    extra = 0
    can_delete = False
    autocomplete_fields = ("section",)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "email", "organization", "active_talks_count",
    )
    list_display_links = ("name",)
    search_fields = ("name", "email", "organization")
    ordering = ("name",)
    list_per_page = 20
    inlines = [TalkInline]
    list_display = (
        "id", "name", "email", "organization", "user",
        "active_talks_count",
    )
    list_select_related = ("user",)
    autocomplete_fields = ("user",)

    def get_queryset(self, request):
        return super().get_queryset(request).with_talk_counts()

    @admin.display(
        description="Активных докладов", ordering="active_talks"
    )
    def active_talks_count(self, obj):
        return obj.active_talks
