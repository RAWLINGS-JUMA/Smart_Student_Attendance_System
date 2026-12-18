from django import forms
from django.contrib.auth import get_user_model
from .models import Lecturer

User = get_user_model()


class LecturerForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(required=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}),
                               help_text='Leave blank when editing to keep the current password.')

    class Meta:
        model = Lecturer
        fields = ['staff_id', 'department', 'phone_number', 'office_location', 'is_active']
        widgets = {
            'staff_id': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'office_location': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
        else:
            self.fields['password'].required = True

    def clean_username(self):
        username = self.cleaned_data['username']
        qs = User.objects.filter(username=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user.pk)
        if qs.exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_staff_id(self):
        staff_id = self.cleaned_data['staff_id']
        qs = Lecturer.objects.filter(staff_id=staff_id)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('This staff ID is already in use.')
        return staff_id

    def save(self, commit=True):
        lecturer = super().save(commit=False)
        data = self.cleaned_data
        if lecturer.pk:
            user = lecturer.user
            user.username = data['username']
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.email = data['email']
            user.phone_number = data.get('phone_number', '')
            user.role = User.Roles.LECTURER
            if data.get('password'):
                user.set_password(data['password'])
            if commit:
                user.save()
        else:
            user = User(
                username=data['username'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                phone_number=data.get('phone_number', ''),
                role=User.Roles.LECTURER,
            )
            user.set_password(data['password'])
            if commit:
                user.save()
            lecturer.user = user
        if commit:
            lecturer.save()
        return lecturer
