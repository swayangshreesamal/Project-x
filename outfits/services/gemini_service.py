"""
outfits/services/gemini_service.py  —  StyleIQ AI Service
Uses the NEW google-genai SDK (pip install google-genai)
"""

import os
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        from google import genai
        api_key = getattr(settings, 'GEMINI_API_KEY', None) or os.getenv('GEMINI_API_KEY', '')
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set in .env")
        _client = genai.Client(api_key=api_key)
    return _client


def generate_outfit(style_data) -> str:
    """Takes a dict or string. Returns AI-generated recommendation text."""
    client = _get_client()

    if isinstance(style_data, dict):
        prompt = _build_prompt(style_data)
    else:
        prompt = (
            "You are a professional fashion stylist.\n\n"
            f"Based on these preferences:\n{style_data}\n\n"
            "Generate:\n1. A complete outfit\n2. Style explanation\n3. Occasion suitability"
        )

    try:
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        err_msg = str(e)
        logger.error("Gemini API error: %s", err_msg)
        return f"AI error: {err_msg}"


def generate_outfit_recommendation(profile_data: dict) -> dict:
    """Full pipeline for quiz_view."""
    try:
        content = generate_outfit(profile_data)
        if content.startswith("AI error:"):
            return {'success': False, 'content': '', 'error': content}
        return {'success': True, 'content': content, 'error': None}
    except Exception as e:
        err = str(e)
        logger.error("Gemini error: %s", err)
        if 'api_key' in err.lower() or 'invalid' in err.lower():
            msg = 'Invalid Gemini API key — check GEMINI_API_KEY in .env'
        elif 'quota' in err.lower() or 'limit' in err.lower():
            msg = 'API quota reached. Please try again shortly.'
        else:
            msg = f'AI error: {err}'
        return {'success': False, 'content': '', 'error': msg}


def _build_prompt(d: dict) -> str:
    BUDGET_MAP = {
        'budget': 'Under ₹1,000', 'mid': '₹1,000–₹5,000',
        'premium': '₹5,000–₹15,000', 'luxury': '₹15,000+',
    }
    budget_label = BUDGET_MAP.get(d.get('budget_range', 'mid'), d.get('budget_range', 'mid'))
    return f"""You are StyleIQ — a world-class AI fashion stylist.

USER PROFILE:
- Name: {d.get('username', 'there')}
- Gender: {d.get('gender', 'unisex')}
- Occasion: {d.get('occasion', 'casual')}
- Style: {d.get('fashion_style', 'minimalist')}
- Colors: {d.get('color_prefs', 'neutral')}
- Budget: {budget_label}
- City: {d.get('city', 'India')}
- Weather: {d.get('weather', 'pleasant')}

Generate with this structure:

## ✨ Your Style Identity
2-3 sentences about their unique style.

## 👗 Today's Outfit
- **Top**: item + color + fabric
- **Bottom**: item + color
- **Footwear**: shoes + reason
- **Accessory 1**: item + tip
- **Accessory 2**: item + tip

## 🎨 Colour Palette
3 colors with brief explanations.

## 💡 Style Tips
3 numbered tips specific to their profile.

## 🛍 Budget Breakdown
Price ranges per item within {budget_label}.

Use editorial, confident tone. Proper markdown formatting.
"""
