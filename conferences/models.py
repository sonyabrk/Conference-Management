from django.db import models
from django.urls import reverse


class Conference(models.Model):
    name = models.CharField("Название конференции", max_length=200)

    class Meta:
        ordering = ["name"]
        verbose_name = "Конференция"
        verbose_name_plural = "Конференции"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "conferences:detail",
            kwargs={"conference_id": self.pk},
        )
