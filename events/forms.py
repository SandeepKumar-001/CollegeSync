from django import forms
from .models import Event , FacultyEvent


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'event_date']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full border border-gray-300 rounded px-3 py-2 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': 'Enter event title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full border border-gray-300 rounded px-3 py-2 text-gray-800 resize-none h-32 focus:outline-none focus:ring-2 focus:ring-blue-400',
                'placeholder': 'Enter event description'
            }),
            'event_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full border border-gray-300 rounded px-3 py-2 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-400'
            }),
        }


class FacultyEventForm(forms.ModelForm):
    class Meta:
        model = FacultyEvent
        fields = ['title', 'description', 'event_date']
