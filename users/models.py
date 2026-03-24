from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended user model with StyleIQ-specific fields."""

    PLAN_CHOICES = [
        ('free', 'Free'),
        ('premium', 'Premium'),
    ]

    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
    city = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.username

    @property
    def is_premium(self):
        return self.plan == 'premium'
