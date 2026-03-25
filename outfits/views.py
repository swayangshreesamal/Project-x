from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StyleProfile, OutfitGeneration
from .forms import StyleQuizForm
from .services.gemini_service import generate_outfit_recommendation


@login_required
def quiz_view(request):
    """
    GET  /outfits/quiz/ → Show the 5-question style quiz
    POST /outfits/quiz/ → Save quiz answers → Call AI → Redirect to results

    How it works:
    1. Check if user already has a StyleProfile (they may have done the quiz before)
    2. Show form pre-filled with their existing answers (or blank form for new users)
    3. On submit: save to style_profiles, call AI, save response to outfit_generations
    4. Redirect to /outfits/result/<id>/
    """
    # Try to load existing profile; if none exists, create a new empty instance
    try:
        profile = request.user.style_profile
    except StyleProfile.DoesNotExist:
        profile = None

    if request.method == 'POST':
        form = StyleQuizForm(request.POST, instance=profile)
        if form.is_valid():
            # Save quiz answers to style_profiles table
            style_profile = form.save(commit=False)
            style_profile.user = request.user
            style_profile.save()

            # Build context dict for AI prompt
            profile_data = {
                'username':      request.user.username,
                'gender':        style_profile.gender,
                'occasion':      style_profile.occasion,
                'fashion_style': style_profile.fashion_style,
                'color_prefs':   style_profile.color_prefs,
                'budget_range':  style_profile.budget_range,
                'city':          request.user.city or 'India',
                'weather':       'pleasant weather',  # Will integrate live weather Day 4
            }

            # Call AI API for fashion recommendation
            ai_result = generate_outfit_recommendation(profile_data)

            if ai_result['success']:
                # Store AI response in outfit_generations table
                generation = OutfitGeneration.objects.create(
                    user=request.user,
                    style_profile=style_profile,
                    occasion=style_profile.occasion,
                    fashion_style=style_profile.fashion_style,
                    color_prefs=style_profile.color_prefs,
                    budget_range=style_profile.budget_range,
                    ai_response=ai_result['content'],
                )
                messages.success(request, '✨ Your personalized style guide is ready!')
                return redirect('outfits:result', pk=str(generation.id))
            else:
                # AI call failed — show error, keep quiz answers saved
                messages.error(request, f'AI service issue: {ai_result["error"]}. Your quiz was saved — try again!')
                return redirect('outfits:quiz')
    else:
        form = StyleQuizForm(instance=profile)

    # Check if user has done the quiz before (for personalised heading)
    is_retake = profile is not None

    return render(request, 'outfits/quiz.html', {
        'form': form,
        'is_retake': is_retake,
    })


@login_required
def result_view(request, pk):
    """
    GET /outfits/result/<uuid>/ → Display AI fashion recommendation

    Shows the AI-generated Markdown recommendation rendered as HTML.
    Also allows saving/unsaving the outfit to their personal collection.
    """
    generation = get_object_or_404(OutfitGeneration, pk=pk, user=request.user)

    # Handle the "Save this look" toggle action
    if request.method == 'POST' and 'toggle_save' in request.POST:
        generation.is_saved = not generation.is_saved
        generation.save(update_fields=['is_saved'])
        action = "saved 💾" if generation.is_saved else "unsaved"
        messages.success(request, f'Look {action} successfully!')
        return redirect('outfits:result', pk=pk)

    return render(request, 'outfits/result.html', {
        'generation': generation,
    })


@login_required
def history_view(request):
    """
    GET /outfits/history/ → Show all past outfit generations for the logged-in user.
    Orders newest first. Paginate later in Day 5.
    """
    generations = OutfitGeneration.objects.filter(user=request.user).order_by('-created_at')[:20]

    return render(request, 'outfits/history.html', {
        'generations': generations,
    })
