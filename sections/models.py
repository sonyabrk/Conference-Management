from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import (
    Case, Count, ExpressionWrapper, F, Q, Value, When,
)
from django.urls import reverse
from django.utils.text import slugify
from unidecode import unidecode

from conferences.models import Conference
from talks.choices import TalkStatus

LARGE_SECTION_CAPACITY = 20


class SectionQuerySet(models.QuerySet):
    def with_talk_counts(self):
        return self.annotate(
            active_talks=Count(
                "talks",
                filter=Q(talks__status=TalkStatus.ACTIVE),
            ),
        )

    def with_free_slots(self):
        return self.with_talk_counts().annotate(
            free_slots=ExpressionWrapper(
                F("capacity") - F("active_talks"),
                output_field=models.IntegerField(),
            ),
        )


class SectionManager(models.Manager.from_queryset(SectionQuerySet)):
    pass


class Section(models.Model):
    name = models.CharField("Название секции", max_length=200)
    conference = models.ForeignKey(
        Conference,
        on_delete=models.PROTECT,
        related_name="sections",
        verbose_name="Конференция",
    )
    capacity = models.PositiveIntegerField(
        "Вместимость",
        validators=[MinValueValidator(1)],
        help_text="Максимальное число докладов в секции.",
    )
    is_large = models.GeneratedField(
        expression=Case(
            When(
                capacity__gte=LARGE_SECTION_CAPACITY,
                then=Value(True),
            ),
            default=Value(False),
            output_field=models.BooleanField(),
        ),
        output_field=models.BooleanField(),
        db_persist=True,
        verbose_name="Большая секция",
    )
    image = models.ImageField(
        "Изображение",
        upload_to="sections/",
        blank=True,
        null=True,
    )
    slug = models.SlugField(
        "URL-идентификатор",
        max_length=180,
        unique=True,
        editable=False,
    )

    objects = SectionManager()

    class Meta:
        ordering = ["name"]
        verbose_name = "Секция"
        verbose_name_plural = "Секции"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("sections:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if self.slug:
            super().save(*args, **kwargs)
            return
        base_slug = slugify(unidecode(self.name))[:150] or "section"
        if self.pk:
            self.slug = f"{base_slug}-{self.pk}"
            super().save(*args, **kwargs)
            return
        super().save(*args, **kwargs)
        self.slug = f"{base_slug}-{self.pk}"
        super().save(update_fields=["slug"])
