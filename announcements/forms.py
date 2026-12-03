
from django import forms
from .models import Announcement


class AnnouncementForm(forms.ModelForm):

    class Meta:
        model = Announcement
        fields = ['title', 'message']

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter announcement title'
            }),
            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Enter announcement details'
            }),
        }
