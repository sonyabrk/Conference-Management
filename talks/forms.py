from django import forms

from sections.models import Section

from .models import Talk
from .validators import validate_time_slot

from .utils import section_is_full, slot_is_taken


class SectionChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.conference.name} — {obj.name}"


def section_queryset():
    return Section.objects.select_related("conference").order_by(
        "conference__name", "name"
    )


class TalkForm(forms.ModelForm):
    section = SectionChoiceField(
        queryset=section_queryset(),
        label="Секция",
        help_text="Секция выбирается внутри её конференции.",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Talk
        fields = ["section", "title", "time_slot"]
        labels = {
            "title": "Название доклада",
            "time_slot": "Тайм-слот",
        }
        help_texts = {
            "time_slot": "Время начала в формате ЧЧ:ММ, например 10:00.",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "time_slot": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "10:00"}
            ),
        }

    def clean_time_slot(self):
        value = self.cleaned_data["time_slot"].strip()
        if len(value) == 4 and value[1] == ":":
            value = f"0{value}"
        return value

    def clean(self):
        cleaned_data = super().clean()
        section = cleaned_data.get("section")
        time_slot = cleaned_data.get("time_slot")
        if section and time_slot:
            exclude_pk = self.instance.pk
            errors = []
            if slot_is_taken(section, time_slot, exclude_pk):
                errors.append("Секция уже занята на выбранное время.")
            if section_is_full(section, exclude_pk):
                errors.append("В секции не осталось свободных мест.")
            if errors:
                raise forms.ValidationError(errors)
        return cleaned_data


class TalkFilterForm(forms.Form):
    time_slot = forms.CharField(
        required=False,
        label="Тайм-слот",
        validators=[validate_time_slot],
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "10:00"}
        ),
    )
    section = SectionChoiceField(
        queryset=section_queryset(),
        required=False,
        label="Секция",
        empty_label="Все секции",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("slot", "По времени"),
            ("section", "По секции"),
            ("title", "По названию"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
