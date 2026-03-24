from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm


def register_view(request):
    """
    Register a new user.
    After registration, log them in and redirect to quiz.
    """
    if request.user.is_authenticated:
        return redirect('quiz')  # already logged in → go straight to quiz

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto-login after registration
            messages.success(request, f"Welcome to StyleIQ, {user.username}! 🎉")
            return redirect('quiz')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """
    Log in an existing user.
    Redirects to 'next' param or quiz page.
    """
    if request.user.is_authenticated:
        return redirect('quiz')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}! 👋")
            # If there was a 'next' URL (e.g., they tried to access a protected page)
            next_url = request.GET.get('next', 'quiz')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm(request)

    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """Log out and redirect to landing page."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, "You have been logged out.")
    return redirect('landing')


@login_required
def profile_view(request):
    """
    Show and update the user's profile.
    @login_required means only logged-in users can access this.
    """
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully! ✅")
            return redirect('profile')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = ProfileUpdateForm(instance=request.user)

    # Get the user's outfit history count for the profile stats
    from outfits.models import OutfitGeneration
    outfit_count = OutfitGeneration.objects.filter(user=request.user).count()
    saved_count = OutfitGeneration.objects.filter(user=request.user, is_saved=True).count()

    context = {
        'form': form,
        'outfit_count': outfit_count,
        'saved_count': saved_count,
    }
    return render(request, 'users/profile.html', context)
