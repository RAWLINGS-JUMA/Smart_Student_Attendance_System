from django import forms
from django.contrib.auth import get_user_model
from academics.models import Department, Programme
from .models import Student

User = get_user_model()


class StudentForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(required=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}),
                               help_text='Leave blank when editing to keep the current password.')

    class Meta:
        model = Student
        fields = ['registration_number', 'department', 'programme', 'year_of_study', 'phone_number', 'photo', 'is_active']
        widgets = {
            'registration_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. REG/2026/001',
            }),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'programme': forms.Select(attrs={'class': 'form-select'}),
            'year_of_study': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'registration_number': 'Registration Number',
        }
        help_texts = {
            'registration_number': 'Enter the student\'s official registration number (required).',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['password'].required = False
        else:
            self.fields['password'].required = True
        self.fields['registration_number'].required = True
        self.order_fields([
            'registration_number', 'first_name', 'last_name', 'email',
            'username', 'password', 'department', 'programme',
            'year_of_study', 'phone_number', 'photo', 'is_active',
        ])

    def clean_username(self):
        username = self.cleaned_data['username']
        qs = User.objects.filter(username=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user.pk)
        if qs.exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_registration_number(self):
        reg = self.cleaned_data['registration_number'].strip()
        if not reg:
            raise forms.ValidationError('Registration number is required.')
        qs = Student.objects.filter(registration_number=reg)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('This registration number is already in use.')
        return reg

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo and hasattr(photo, 'size'):
            if photo.size > 2 * 1024 * 1024:
                raise forms.ValidationError('Photo size must not exceed 2MB.')
            valid = ['image/jpeg', 'image/png', 'image/jpg']
            if hasattr(photo, 'content_type') and photo.content_type not in valid:
                raise forms.ValidationError('Only JPG and PNG images are allowed.')
        return photo

    def save(self, commit=True):
        student = super().save(commit=False)
        data = self.cleaned_data
        if student.pk:
            user = student.user
            user.username = data['username']
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.email = data['email']
            user.phone_number = data.get('phone_number', '')
            user.role = User.Roles.STUDENT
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
                role=User.Roles.STUDENT,
            )
            user.set_password(data['password'])
            if commit:
                user.save()
            student.user = user
        if commit:
            student.save()
        return student
