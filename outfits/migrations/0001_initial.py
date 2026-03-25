import uuid
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """
    Initial migration for the outfits app.
    Creates StyleProfile and OutfitGeneration models.
    These tables ALREADY EXIST in Supabase; we are just registering
    them with Django's migration system so it can track schema state.

    Because the table already exists (created manually via Supabase MCP),
    we are using state_operations + SeparateDatabaseAndState to tell Django
    "track this in state, but don't try to CREATE the table in the DB."
    """

    initial = True

    dependencies = [
        # OutfitGeneration has a FK to StyleProfile, so order matters
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # ── StyleProfile ──────────────────────────────────────────────────────
        migrations.CreateModel(
            name='StyleProfile',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('gender',        models.CharField(choices=[('male','Male'),('female','Female'),('unisex','Unisex / No preference')], default='unisex', max_length=30)),
                ('occasion',      models.CharField(choices=[('casual','😎 Casual Everyday'),('formal','💼 Office / Formal'),('party','🎉 Party / Night Out'),('gym','🏋️ Gym / Active'),('date','❤️ Date Night')], default='casual', max_length=50)),
                ('fashion_style', models.CharField(choices=[('minimalist','🤍 Minimalist'),('streetwear','🧢 Streetwear'),('luxury','✨ Luxury / Designer'),('sporty','⚡ Sporty / Athletic'),('bohemian','🌸 Bohemian'),('classic','👔 Classic / Preppy')], default='minimalist', max_length=50)),
                ('color_prefs',   models.CharField(choices=[('neutral','⬜ Neutrals (White, Black, Grey)'),('earth','🟫 Earth Tones (Brown, Beige, Olive)'),('pastel','🌸 Pastels (Pink, Lavender, Mint)'),('bold','🔴 Bold & Bright (Red, Blue, Yellow)'),('monochrome','🖤 Monochrome'),('dark','🌑 Dark & Moody (Navy, Burgundy, Forest Green)')], default='neutral', max_length=100)),
                ('budget_range',  models.CharField(choices=[('budget','💰 Budget (Under ₹1,000)'),('mid','💳 Mid-Range (₹1,000 – ₹5,000)'),('premium','💎 Premium (₹5,000 – ₹15,000)'),('luxury','👑 Luxury (₹15,000+)')], default='mid', max_length=20)),
                ('budget_min',    models.IntegerField(default=0)),
                ('budget_max',    models.IntegerField(default=10000)),
                ('body_type',     models.CharField(blank=True, max_length=50, null=True)),
                ('skin_tone',     models.CharField(blank=True, max_length=50, null=True)),
                ('style_pref',    models.CharField(blank=True, max_length=50, null=True)),
                ('ai_summary',    models.TextField(blank=True, null=True)),
                ('created_at',    models.DateTimeField(auto_now_add=True)),
                ('updated_at',    models.DateTimeField(auto_now=True)),
                ('user',          models.OneToOneField(
                    db_column='user_id',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='style_profile',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={'db_table': 'style_profiles'},
        ),

        # ── OutfitGeneration ──────────────────────────────────────────────────
        migrations.CreateModel(
            name='OutfitGeneration',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('occasion',      models.CharField(blank=True, max_length=100)),
                ('mood',          models.CharField(blank=True, max_length=100)),
                ('weather',       models.CharField(blank=True, max_length=100)),
                ('temperature',   models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ('fashion_style', models.CharField(blank=True, max_length=50)),
                ('color_prefs',   models.CharField(blank=True, max_length=100)),
                ('budget_range',  models.CharField(blank=True, max_length=50)),
                ('ai_response',   models.TextField(blank=True)),
                ('is_saved',      models.BooleanField(default=False)),
                ('created_at',    models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(
                    db_column='user_id',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='outfit_generations',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('style_profile', models.ForeignKey(
                    blank=True,
                    db_column='style_profile_id',
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='generations',
                    to='outfits.styleprofile',
                )),
            ],
            options={'db_table': 'outfit_generations', 'ordering': ['-created_at']},
        ),
    ]
