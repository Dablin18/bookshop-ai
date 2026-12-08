
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import RegisterForm


def register_view(request):
    """Register a new user and log them into the application."""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("user_auth:profile")
    else:
        form = RegisterForm()

    return render(request, "user_auth/register.html", {"form": form})


@login_required
def profile_view(request):
    """Display the profile page for the authenticated user."""
    return render(request, "user_auth/profile.html")
