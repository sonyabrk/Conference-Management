from django.core.validators import RegexValidator

validate_time_slot = RegexValidator(
    regex=r"^([01]\d|2[0-3]):[0-5]\d$",
    message="Укажите время в формате ЧЧ:ММ, например 10:00.",
)
