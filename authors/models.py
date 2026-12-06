from django.db import models
from django.db.models import Count, Q
from django.urls import reverse
from django.conf import settings

from talks.choices import TalkStatus


class AuthorQuerySet(models.QuerySet):
    def with_talk_counts(self):
        return self.annotate(
            active_talks=Count(
                "talks",
                filter=Q(talks__status=TalkStatus.ACTIVE),
            ),
        )

    def for_user(self, user):
        author, _ = self.get_or_create(
            user=user,
            defaults={
                "name": user.name or user.username,
                "email": user.email,
            },
        )
        return author


class AuthorManager(models.Manager.from_queryset(AuthorQuerySet)):
    pass


class Author(models.Model):
    name = models.CharField("ФИО", max_length=200)
    email = models.EmailField("Электронная почта", blank=True)
    organization = models.CharField(
        "Организация", max_length=200, blank=True
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="author_profile",
        verbose_name="Учётная запись",
        help_text="Пользователь, от имени которого подаются доклады.",
    )

    objects = AuthorManager()

    class Meta:
        ordering = ["name"]
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("authors:detail", kwargs={"author_id": self.pk})
