from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrator'
        LECTURER = 'LECTURER', 'Lecturer'
        STUDENT = 'STUDENT', 'Student'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.ADMIN)
    phone_number = models.CharField(max_length=30, blank=True)
    must_change_password = models.BooleanField(default=False)
    is_active_account = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        # Keep Django's is_active in sync for login blocking
        if not self.is_active_account:
            self.is_active = False
        super().save(*args, **kwargs)

    @property
    def is_admin(self):
        return self.role == self.Roles.ADMIN or self.is_superuser

    @property
    def is_lecturer(self):
        return self.role == self.Roles.LECTURER

    @property
    def is_student(self):
        return self.role == self.Roles.STUDENT

    def __str__(self):
        full = self.get_full_name().strip()
        return full or self.username


class SystemSetting(models.Model):
    """Singleton-like settings for configurable thresholds and policies."""
    university_name = models.CharField(
        max_length=200,
        default='Smart Student Attendance System',
        help_text='Displayed on the login page and system branding.',
    )
    satisfactory_min = models.PositiveIntegerField(default=75)
    warning_min = models.PositiveIntegerField(default=60)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'System setting'

    def __str__(self):
        return f"{self.university_name} - thresholds (Satisfactory>={self.satisfactory_min}%, Warning>={self.warning_min}%)"

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class AuditLog(models.Model):
    class Actions(models.TextChoices):
        CREATE = 'CREATE', 'Create'
        UPDATE = 'UPDATE', 'Update'
        DELETE = 'DELETE', 'Delete'
        LOGIN = 'LOGIN', 'Login'
        LOGOUT = 'LOGOUT', 'Logout'
        SUBMIT = 'SUBMIT', 'Submit'
        CORRECT = 'CORRECT', 'Correction'

    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=Actions.choices)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.action} {self.model_name} #{self.object_id}"
