from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from outfits.models import OutfitGeneration  # Import for stats count


def register_view(request):
    """
    GET  /register/ → show blank registration form
    POST /register/ → validate, save user, auto-login, redirect to quiz
    
    Why auto-login? Better UX — no need to log in right after signing up.
    """
    if request.user.is_authenticated:
        return redirect('outfits:quiz')  # Already logged in, skip to app

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()                          # Creates user in DB
                login(request, user)                        # Auto-login
                messages.success(request, f'Welcome to StyleIQ, {user.username}! 🎉 Let\'s find your style.')
                return redirect('outfits:quiz')
            except IntegrityError as e:
                # Safety net: DB unique constraint hit despite form validation
                err = str(e).lower()
                if 'email' in err:
                    form.add_error('email', 'An account with this email already exists. Try logging in.')
                elif 'username' in err:
                    form.add_error('username', 'This username is taken. Please choose another.')
                else:
                    form.add_error(None, 'Registration failed. Please try again with different details.')
    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """
    GET  /login/ → show login form
    POST /login/ → authenticate against DB, redirect to 'next' or quiz
    
    The 'next' parameter comes from @login_required redirects.
    """
    if request.user.is_authenticated:
        return redirect('outfits:quiz')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)  # Pass request for CSRF
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}! ✦')
            next_url = request.POST.get('next') or request.GET.get('next') or 'outfits:quiz'
            return redirect(next_url)
    else:
        form = LoginForm(request)

    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """
    POST /logout/ → clear session and redirect to landing page.
    We only allow POST (not GET) for logout to prevent CSRF attacks.
    """
    logout(request)
    messages.info(request, 'You have been logged out. See you soon! 👋')
    return redirect('landing')


@login_required
def profile_view(request):
    """
    GET  /profile/ → show profile with stats (total & saved outfits)
    POST /profile/ → save changes (first name, last name, email, city)
    
    @login_required redirects unauthenticated users to /login/?next=/profile/
    """
    # Safely count outfits — returns 0 if outfits app isn't set up yet
    try:
        total_outfits = OutfitGeneration.objects.filter(user=request.user).count()
        saved_outfits = OutfitGeneration.objects.filter(
            user=request.user, is_saved=True
        ).count()
    except Exception:
        total_outfits = 0
        saved_outfits = 0

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully! ✓')
            return redirect('users:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    context = {
        'form': form,
        'total_outfits': total_outfits,
        'saved_outfits': saved_outfits,
    }
    return render(request, 'users/profile.html', context)
