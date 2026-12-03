
from django import forms
from .models import Event


class EventForm(forms.ModelForm):

    class Meta:
        model = Event

        fields = [
            'title',
            'description',
            'location',
            'start_date',
            'end_date',
            'status',
        ]

        widgets = {
            'start_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),

            'end_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),

            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }
