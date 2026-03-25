from django import forms
from .models import StyleProfile


class StyleQuizForm(forms.ModelForm):
    """
    The 5-question style quiz form.
    Each field maps directly to a column in style_profiles table.
    Uses radio-style selects for a clean UX.
    """

    class Meta:
        model = StyleProfile
        fields = ('gender', 'occasion', 'fashion_style', 'color_prefs', 'budget_range')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the blank "-------" default option from all select fields
        for field_name, field in self.fields.items():
            if hasattr(field, 'choices'):
                field.widget.attrs['class'] = 'form-select form-select-lg'
                # Add a meaningful placeholder
                field.empty_label = None  # removes "---" option for ModelChoiceField
