
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import UserProfile, StudentProfile


class UserCreateForm(UserCreationForm):

    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        label="User Role"
    )

    student_id = forms.CharField(
        max_length=30,
        required=False
    )

    department = forms.CharField(
        max_length=100,
        required=False
    )

    batch = forms.CharField(
        max_length=20,
        required=False
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

    def clean(self):
        cleaned_data = super().clean()

        role = cleaned_data.get('role')

        if role == 'STUDENT':

            if not cleaned_data.get('student_id'):
                self.add_error(
                    'student_id',
                    'Student ID is required.'
                )

            if not cleaned_data.get('department'):
                self.add_error(
                    'department',
                    'Department is required.'
                )

            if not cleaned_data.get('batch'):
                self.add_error(
                    'batch',
                    'Batch is required.'
                )

        return cleaned_data

    @transaction.atomic
    def save(self, commit=True):

        user = super().save(commit=False)

        user.email = self.cleaned_data['email']

        if commit:
            user.save()

            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

            if self.cleaned_data['role'] == 'STUDENT':

                StudentProfile.objects.create(
                    user=user,
                    student_id=self.cleaned_data['student_id'],
                    department=self.cleaned_data['department'],
                    batch=self.cleaned_data['batch']
                )

        return user
