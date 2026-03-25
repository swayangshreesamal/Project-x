from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


# ─── Registration Form ────────────────────────────────────────────────────────

class RegisterForm(UserCreationForm):
    """
    Signup form used on /register/.
    Adds email and city to Django's default registration fields.
    password1 and password2 come from UserCreationForm automatically.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'you@example.com',
            'id': 'id_email'
        })
    )
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g. Mumbai, Delhi, Bangalore',
            'id': 'id_city'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'city', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to all fields
        self.fields['username'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': 'Choose a username',
            'id': 'id_username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': '••••••••',
            'id': 'id_password1'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': '••••••••',
            'id': 'id_password2'
        })
        # Remove verbose help texts
        self.fields['username'].help_text = ''
        self.fields['password1'].help_text = 'Minimum 8 characters.'
        self.fields['password2'].help_text = ''

    def clean_email(self):
        """Ensure email is not already registered — shows a friendly error instead of a 500 crash."""
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists. Try logging in instead.'
            )
        return email

    def clean_username(self):
        """Ensure username is not taken — case-insensitive check."""
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'This username is already taken. Please choose a different one.'
            )
        return username


# ─── Login Form ───────────────────────────────────────────────────────────────

class LoginForm(AuthenticationForm):
    """
    Login form. Uses Django's AuthenticationForm, just adds Bootstrap styling.
    username + password fields come from AuthenticationForm.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': 'Your username',
            'id': 'id_login_username',
            'autofocus': True
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': '••••••••',
            'id': 'id_login_password'
        })


# ─── Profile Update Form ──────────────────────────────────────────────────────

class ProfileUpdateForm(forms.ModelForm):
    """
    Lets logged-in users update their first name, last name, email, and city.
    The city field is used to power weather-based outfit suggestions.
    """
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'city')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'First Name',
                'id': 'id_first_name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Last Name',
                'id': 'id_last_name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'your@email.com',
                'id': 'id_profile_email'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'e.g. Mumbai',
                'id': 'id_profile_city'
            }),
        }
