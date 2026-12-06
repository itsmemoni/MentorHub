
from django import forms
from .models import ProjectRecord, Submission


class ProjectCreateForm(forms.ModelForm):

    class Meta:
        model = ProjectRecord

        fields = [
            'title',
            'description'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter your project title'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Enter your project description',
                'rows': 5
            }),
        }

class SubmissionForm(forms.ModelForm):

    class Meta:
        model = Submission

        fields = [
            'description',
            'file'
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'placeholder': 'Enter your project progress details',
                'rows': 5
            }),
        }

        labels = {
            'description': 'Submission Description',
            'file': 'Upload Project File'
        }
