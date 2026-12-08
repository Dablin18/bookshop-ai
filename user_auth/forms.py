
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils.translation import gettext_lazy as _

from .models import CustomUser


class RegisterForm(UserCreationForm):
    """Provide a registration form for creating a new user."""

    username = forms.CharField(
        label=_('Ім’я користувача'),
        max_length=150
    )

    email = forms.EmailField(
        label=_('Електронна пошта'),
        required=True
    )

    password1 = forms.CharField(
        label=_('Пароль'),
        widget=forms.PasswordInput
    )

    password2 = forms.CharField(
        label=_('Підтвердження пароля'),
        widget=forms.PasswordInput
    )

    class Meta:
        model = CustomUser
        fields = ("username", "email", "password1", "password2")
