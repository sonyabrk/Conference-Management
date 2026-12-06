from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
)

from .models import User


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Неверное имя пользователя или пароль.",
        "inactive": "Учётная запись отключена.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["password"].label = "Пароль"


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(label="Логин")
    name = forms.CharField(label="Имя для отображения")
    email = forms.EmailField(label="Электронная почта", required=True)

    class Meta:
        model = User
        fields = ("username", "name", "email")

    field_order = ["username", "name", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с такой почтой уже зарегистрирован."
            )
        return email


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "email")
        labels = {
            "name": "Имя для отображения",
            "email": "Электронная почта",
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        others = User.objects.filter(email__iexact=email)
        if others.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                "Эта почта уже используется другим пользователем."
            )
        return email
