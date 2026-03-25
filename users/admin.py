from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for the StyleIQ User model."""

    # Fields shown in the user list
    list_display = ('username', 'email', 'plan', 'city', 'is_active', 'date_joined')
    list_filter = ('plan', 'is_active', 'is_staff')

    # Add extra StyleIQ fields to the change form
    fieldsets = BaseUserAdmin.fieldsets + (
        ('StyleIQ', {'fields': ('plan', 'city')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('StyleIQ', {'fields': ('plan', 'city')}),
    )
