from django.urls import path
from . import views

app_name = 'users'  # Namespace: use 'users:login', 'users:register', etc.

urlpatterns = [
    # /register/ — Create new account
    path('register/', views.register_view, name='register'),

    # /login/ — Sign in to existing account
    path('login/', views.login_view, name='login'),

    # /logout/ — Sign out (POST only)
    path('logout/', views.logout_view, name='logout'),

    # /profile/ — View and edit profile (login required)
    path('profile/', views.profile_view, name='profile'),
]
