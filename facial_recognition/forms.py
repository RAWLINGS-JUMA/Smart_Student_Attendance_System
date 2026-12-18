from django import forms

from attendance.models import AttendanceRecord


class FaceRegistrationForm(forms.Form):
    image = forms.ImageField(
        label='Face photo',
        help_text='Upload a clear, front-facing photo with only one person and good lighting.',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
    )
    consent = forms.BooleanField(
        label='I voluntarily consent to the storage and use of this face image for attendance verification.',
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )


class FaceVerificationForm(forms.Form):
    image = forms.ImageField(
        label='Attendance photo',
        help_text='Upload a clear photo of the student to verify against registered face templates.',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
    )
    status = forms.ChoiceField(
        label='Status after successful verification',
        choices=AttendanceRecord.Status.choices,
        initial=AttendanceRecord.Status.PRESENT,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )


class ManualVerificationForm(forms.Form):
    student = forms.ModelChoiceField(
        queryset=None,
        label='Student',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    status = forms.ChoiceField(
        label='Attendance status',
        choices=AttendanceRecord.Status.choices,
        initial=AttendanceRecord.Status.PRESENT,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    remarks = forms.CharField(
        label='Remarks (optional)',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Verified manually - camera unavailable'}),
    )

    def __init__(self, students, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['student'].queryset = students
