from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter your feedback here...'
            }),
        }
        labels = {
            'message': 'Your Feedback',
        }
        help_texts = {
            'message': 'Please provide your feedback or suggestions.',
        }
