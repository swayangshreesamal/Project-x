import uuid
from django.db import models
from django.conf import settings


# ─── Style Profile (Quiz Results) ─────────────────────────────────────────────

class StyleProfile(models.Model):
    """
    Stores quiz answers for each user.
    Created the first time a user completes the style quiz.
    Updated every time they retake the quiz.

    Maps to 'style_profiles' table in Supabase.
    """

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('unisex', 'Unisex / No preference'),
    ]

    OCCASION_CHOICES = [
        ('casual', '😎 Casual Everyday'),
        ('formal', '💼 Office / Formal'),
        ('party', '🎉 Party / Night Out'),
        ('gym', '🏋️ Gym / Active'),
        ('date', '❤️ Date Night'),
    ]

    FASHION_STYLE_CHOICES = [
        ('minimalist', '🤍 Minimalist'),
        ('streetwear', '🧢 Streetwear'),
        ('luxury', '✨ Luxury / Designer'),
        ('sporty', '⚡ Sporty / Athletic'),
        ('bohemian', '🌸 Bohemian'),
        ('classic', '👔 Classic / Preppy'),
    ]

    COLOR_CHOICES = [
        ('neutral', '⬜ Neutrals (White, Black, Grey)'),
        ('earth', '🟫 Earth Tones (Brown, Beige, Olive)'),
        ('pastel', '🌸 Pastels (Pink, Lavender, Mint)'),
        ('bold', '🔴 Bold & Bright (Red, Blue, Yellow)'),
        ('monochrome', '🖤 Monochrome'),
        ('dark', '🌑 Dark & Moody (Navy, Burgundy, Forest Green)'),
    ]

    BUDGET_CHOICES = [
        ('budget', '💰 Budget (Under ₹1,000)'),
        ('mid', '💳 Mid-Range (₹1,000 – ₹5,000)'),
        ('premium', '💎 Premium (₹5,000 – ₹15,000)'),
        ('luxury', '👑 Luxury (₹15,000+)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='style_profile',
        db_column='user_id'
    )

    gender         = models.CharField(max_length=30, choices=GENDER_CHOICES, default='unisex')
    occasion       = models.CharField(max_length=50, choices=OCCASION_CHOICES, default='casual')
    color_prefs    = models.CharField(max_length=100, choices=COLOR_CHOICES, default='neutral')
    fashion_style  = models.CharField(max_length=50, choices=FASHION_STYLE_CHOICES, default='minimalist')
    budget_min     = models.IntegerField(default=0)      # Kept for DB compatibility
    budget_max     = models.IntegerField(default=10000)  # Kept for DB compatibility
    budget_range   = models.CharField(max_length=20, choices=BUDGET_CHOICES, default='mid')

    # Legacy fields kept as-is
    body_type  = models.CharField(max_length=50, blank=True, null=True)
    skin_tone  = models.CharField(max_length=50, blank=True, null=True)
    style_pref = models.CharField(max_length=50, blank=True, null=True)

    # AI-generated summary text (stored after AI call)
    ai_summary  = models.TextField(blank=True, null=True)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'style_profiles'

    def __str__(self):
        return f"{self.user.username}'s style profile ({self.fashion_style})"

    @property
    def budget_display(self):
        """Returns human-readable budget label."""
        return dict(self.BUDGET_CHOICES).get(self.budget_range, self.budget_range)


# ─── Outfit Generation (AI Results) ──────────────────────────────────────────

class OutfitGeneration(models.Model):
    """
    Stores each AI-generated outfit request and the AI API response.
    Created every time a user generates an outfit.

    Maps to 'outfit_generations' table in Supabase.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='outfit_generations',
        db_column='user_id'
    )

    style_profile = models.ForeignKey(
        StyleProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generations',
        db_column='style_profile_id'
    )

    # Quiz context snapshot (stored so history is accurate even if quiz changes)
    occasion      = models.CharField(max_length=100, blank=True)
    mood          = models.CharField(max_length=100, blank=True)
    weather       = models.CharField(max_length=100, blank=True)
    temperature   = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fashion_style = models.CharField(max_length=50, blank=True)
    color_prefs   = models.CharField(max_length=100, blank=True)
    budget_range  = models.CharField(max_length=50, blank=True)

    # AI response — stored as plain text (Markdown)
    ai_response   = models.TextField(blank=True)

    is_saved      = models.BooleanField(default=False)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'outfit_generations'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} – {self.occasion} ({self.created_at.date()})"
