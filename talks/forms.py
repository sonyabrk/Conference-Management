from django import forms

from authors.models import Author
from sections.models import Section

from .models import Talk
from .validators import validate_time_slot


class TalkForm(forms.ModelForm):
    class Meta:
        model = Talk
        fields = ["section", "author", "title", "time_slot"]
        labels = {
            "section": "Секция",
            "author": "Автор",
            "title": "Название доклада",
            "time_slot": "Тайм-слот",
        }
        help_texts = {
            "section": "Выберите секцию для доклада.",
            "time_slot": "Время начала в формате ЧЧ:ММ, например 10:00.",
        }
        widgets = {
            "section": forms.Select(attrs={"class": "form-select"}),
            "author": forms.Select(attrs={"class": "form-select"}),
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


class TalkFilterForm(forms.Form):
    time_slot = forms.CharField(
        required=False,
        label="Тайм-слот",
        validators=[validate_time_slot],
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "10:00"}
        ),
    )
    section = forms.ModelChoiceField(
        queryset=Section.objects.order_by("name"),
        required=False,
        label="Секция",
        empty_label="Все секции",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    author = forms.ModelChoiceField(
        queryset=Author.objects.order_by("name"),
        required=False,
        label="Автор",
        empty_label="Все авторы",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("slot", "По времени"),
            ("section", "По секции"),
            ("author", "По автору"),
            ("title", "По названию"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
