from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from authors.models import Author

from .models import User


class AuthorInline(admin.StackedInline):
    model = Author
    fields = ("name", "email", "organization", "talks_list")
    readonly_fields = ("talks_list",)
    extra = 0
    can_delete = False

    @admin.display(description="Активные заявки на доклады")
    def talks_list(self, obj):
        if not obj.pk:
            return "—"
        titles = obj.talks.active().values_list("title", flat=True)
        return ", ".join(titles) or "—"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "id", "username", "name", "email", "is_staff", "is_active",
    )
    list_display_links = ("id", "name")
    search_fields = ("username", "name", "email")
    ordering = ("name",)
    list_per_page = 20
    inlines = (AuthorInline,)

    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {"fields": ("name",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": ("name", "email")}),
    )
