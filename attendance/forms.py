from django import forms
from .models import AttendanceRecord


class AttendanceRecordForm(forms.ModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ['status', 'arrival_time', 'departure_time', 'remarks']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'arrival_time': forms.TimeInput(attrs={'class': 'form-control form-control-sm', 'type': 'time'}),
            'departure_time': forms.TimeInput(attrs={'class': 'form-control form-control-sm', 'type': 'time'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'placeholder': 'Optional remark'}),
        }
