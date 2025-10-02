from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import RegisterView

app_name = "users"  # Определение пространства имен

urlpatterns = [
    path(
        "login/", LoginView.as_view(template_name="users/login.html"), name="login"
    ),  # Вход
    path(
        "logout/", LogoutView.as_view(next_page="reserv:home"), name="logout"
    ),  # Прямое перенаправление после выхода
    path("register/", RegisterView.as_view(), name="register"),  # Регистрация
]
