from django import forms

from conferences.models import Conference
from talks.validators import validate_time_slot

from .models import Section


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ["name", "conference", "capacity", "image"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "conference": forms.Select(attrs={"class": "form-select"}),
            "capacity": forms.NumberInput(
                attrs={"class": "form-control"}
            ),
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }


class SectionFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Название"}
        ),
    )
    conference = forms.ModelChoiceField(
        queryset=Conference.objects.order_by("name"),
        required=False,
        label="Конференция",
        empty_label="Все конференции",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    min_free = forms.IntegerField(
        required=False,
        min_value=0,
        label="Свободных мест не менее",
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("name", "По названию"),
            ("capacity", "По вместимости"),
            ("free", "По свободным местам"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    direction = forms.ChoiceField(
        required=False,
        label="Порядок",
        choices=[("asc", "По возрастанию"), ("desc", "По убыванию")],
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class SlotSearchForm(forms.Form):
    time_slot = forms.CharField(
        label="Тайм-слот",
        validators=[validate_time_slot],
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "10:00"}
        ),
    )
