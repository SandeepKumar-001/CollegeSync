from django import forms
from .models import Attendance
from users.models import Student

class AttendanceForm(forms.Form):
    student = forms.ModelChoiceField(queryset=Student.objects.none(), widget=forms.Select(attrs={"class":"form-control"}))
    status = forms.ChoiceField(choices=Attendance.ATTENDANCE_CHOICES, widget=forms.Select(attrs={"class":"form-control"}))

    def __init__(self, department=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if department:
            self.fields['student'].queryset = Student.objects.filter(department=department)
