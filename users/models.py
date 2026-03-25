import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model for StyleIQ.
    Extends Django's built-in user with fashion-specific fields.
    
    id      → UUID primary key (matches Supabase schema)
    plan    → 'free' or 'premium' (determines feature access)
    city    → used to fetch live weather for outfit suggestions
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    PLAN_CHOICES = [
        ('free', 'Free'),
        ('premium', 'Premium'),
    ]

    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default='free'
    )

    city = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Your city for live weather-based outfit suggestions"
    )

    class Meta:
        # Maps to the 'users' table in Supabase PostgreSQL
        db_table = 'users'

    def __str__(self):
        return self.username

    @property
    def is_premium(self):
        """Helper property – returns True if user has premium plan."""
        return self.plan == 'premium'
