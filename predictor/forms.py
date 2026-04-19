from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import HealthRecord

class HealthForm(forms.ModelForm):
    class Meta:
        model = HealthRecord
        fields = [
            'name',
            'age',
            'weight',
            'height',
            'sleep_hours',
            'exercise_days',
            'stress_level',
            'smoking',
            'family_history',
            'sugar_intake'
        ]


class RegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']