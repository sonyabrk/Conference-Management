from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from authors.models import Author

from .forms import CustomUserCreationForm, UserProfileForm
from .models import User


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("users:register_done")

    def form_valid(self, form):
        response = super().form_valid(form)
        Author.objects.for_user(self.object)
        return response


class RegisterDoneView(TemplateView):
    template_name = "registration/register_done.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        # Всегда текущий пользователь, а не id из адреса.
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        Author.objects.filter(user=self.object).update(
            name=self.object.name,
            email=self.object.email,
        )
        messages.success(self.request, "Профиль сохранён.")
        return response
