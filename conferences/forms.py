from django import forms

from .models import Conference


class ConferenceForm(forms.ModelForm):
    class Meta:
        model = Conference
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
        }
