from django.contrib import admin, messages

from .models import Talk
from .utils import section_is_full, slot_is_taken


@admin.register(Talk)
class TalkAdmin(admin.ModelAdmin):
    list_display = (
        "id", "title", "section", "author", "time_slot", "status",
    )
    list_display_links = ("title",)
    list_filter = ("status", "section__conference", "section")
    search_fields = ("title", "section__name", "author__name")
    ordering = ("time_slot", "id")
    list_per_page = 20
    list_select_related = ("section", "author")
    autocomplete_fields = ("section", "author")
    actions = ("cancel_talks", "complete_talks", "restore_talks")

    @admin.action(description="Отменить выбранные заявки")
    def cancel_talks(self, request, queryset):
        count = 0
        for talk in queryset.active():
            talk.cancel()
            count += 1
        self.message_user(
            request, f"Отменено заявок: {count}.", messages.SUCCESS
        )

    @admin.action(description="Отметить как завершённые")
    def complete_talks(self, request, queryset):
        count = 0
        for talk in queryset.active():
            talk.complete()
            count += 1
        self.message_user(
            request, f"Завершено заявок: {count}.", messages.SUCCESS
        )

    @admin.action(description="Вернуть в активные")
    def restore_talks(self, request, queryset):
        restored = skipped = 0
        for talk in queryset.cancelled():
            busy = slot_is_taken(talk.section, talk.time_slot, talk.pk)
            if busy or section_is_full(talk.section, talk.pk):
                skipped += 1
                continue
            talk.restore()
            restored += 1
        self.message_user(
            request, f"Возвращено заявок: {restored}.", messages.SUCCESS
        )
        if skipped:
            self.message_user(
                request,
                f"Не возвращено из-за занятого слота или мест: {skipped}.",
                messages.WARNING,
            )
