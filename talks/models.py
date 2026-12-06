from django.db import models
from django.urls import reverse

from .choices import TalkStatus
from .validators import validate_time_slot


class TalkQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=TalkStatus.ACTIVE)

    def cancelled(self):
        return self.filter(status=TalkStatus.CANCELLED)

    def completed(self):
        return self.filter(status=TalkStatus.COMPLETED)

    def for_slot(self, time_slot):
        return self.filter(time_slot=time_slot)


class TalkManager(models.Manager.from_queryset(TalkQuerySet)):
    pass


class Talk(models.Model):
    Status = TalkStatus

    section = models.ForeignKey(
        "sections.Section",
        on_delete=models.PROTECT,
        related_name="talks",
        verbose_name="Секция",
    )
    author = models.ForeignKey(
        "authors.Author",
        on_delete=models.PROTECT,
        related_name="talks",
        verbose_name="Автор",
    )
    title = models.CharField("Название доклада", max_length=300)
    time_slot = models.CharField(
        "Тайм-слот",
        max_length=5,
        validators=[validate_time_slot],
        help_text="Время начала в формате ЧЧ:ММ, например 10:00.",
    )
    status = models.CharField(
        "Статус заявки",
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    objects = TalkManager()

    class Meta:
        ordering = ["time_slot", "pk"]
        verbose_name = "Заявка на доклад"
        verbose_name_plural = "Заявки на доклады"
        permissions = [
            ("cancel_talk", "Может отменять любые заявки"),
        ]

    def __str__(self):
        return f"{self.title} — {self.author} ({self.time_slot})"

    def get_absolute_url(self):
        return reverse("talks:detail", kwargs={"talk_id": self.pk})

    def cancel(self):
        self.status = self.Status.CANCELLED
        self.save(update_fields=["status"])

    def complete(self):
        self.status = self.Status.COMPLETED
        self.save(update_fields=["status"])

    def restore(self):
        self.status = self.Status.ACTIVE
        self.save(update_fields=["status"])
