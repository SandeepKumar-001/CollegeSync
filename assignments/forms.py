from django import forms
from .models import Assignment ,AssignmentSubmission

class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ["title", "topic"]   # ✅ only include the existing fields
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Assignment title"
            }),
            "topic": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Topic or description"
            }),
        }


class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ["file"]