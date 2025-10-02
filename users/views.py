from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import FormView

from .forms import CustomUserCreationForm

# Create your views here.


class RegisterView(FormView):
    form_class = CustomUserCreationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        user = form.save()

        subject = "Добро пожаловать на наш сайт!"
        message = "Уважаемый пользователь.\n\nСпасибо за регистрацию на нашем сайте!"
        send_mail(subject, message, settings.EMAIL_HOST_USER, [user.email])

        return super().form_valid(form)


class CustomLoginView(LoginView):
    template_name = "users/login.html"
    next_page = "reserv:home"


class CustomLogoutView(View):
    def post(self, request):
        logout(request)  # Выход пользователя
        messages.success(request, "Вы успешно вышли из системы.")  # Сообщение о выходе
        return redirect("login")
