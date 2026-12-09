
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(
        label='ФИО',
        max_length=150
    )

    email = forms.EmailField(
        label='Электронная почта'
    )

    consent = forms.BooleanField(
        label='Согласен(на) на обработку персональных данных',
        required=True
    )

    class Meta:
        model = User
        fields = (
            'full_name',
            'username',
            'email',
            'password1',
            'password2',
            'consent',
        )

    def clean_full_name(self):
        full_name = self.cleaned_data['full_name']

        import re
        if not re.fullmatch(r'[А-Яа-яЁё\s-]+', full_name):
            raise forms.ValidationError(
                'ФИО должно содержать только кириллицу, пробелы и дефис.'
            )

        return full_name

    def clean_username(self):
        username = self.cleaned_data['username']

        import re
        if not re.fullmatch(r'[A-Za-z-]+', username):
            raise forms.ValidationError(
                'Логин должен содержать только латинские буквы и дефис.'
            )

        return username
