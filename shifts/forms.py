
from django import forms
from .models import Shift


class ShiftForm(forms.ModelForm):

    class Meta:
        model = Shift

        fields = [
            'event',
            'title',
            'description',
            'start_time',
            'end_time',
            'capacity'
        ]

        widgets = {
            'start_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 3}
            ),
        }
