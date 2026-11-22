from django.db import models


class TalkStatus(models.TextChoices):
    ACTIVE = "active", "Активна"
    CANCELLED = "cancelled", "Отменена"
    COMPLETED = "completed", "Завершена"
