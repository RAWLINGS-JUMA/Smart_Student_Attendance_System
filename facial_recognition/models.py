from django.conf import settings
from django.db import models
from django.utils import timezone

from students.models import Student


def face_image_path(instance, filename):
    return f"faces/{instance.student.registration_number}/{filename}"


class FacialTemplate(models.Model):
    """Consent-based facial template for the optional recognition module."""

    student = models.OneToOneField(
        Student, on_delete=models.CASCADE, related_name='facial_template'
    )
    image = models.ImageField(upload_to=face_image_path, null=True, blank=True)
    # Serialised recogniser data (labels + normalised face samples).
    encoding = models.BinaryField(null=True, blank=True)
    consent_given = models.BooleanField(default=False)
    consent_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    consent_withdrawn_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Facial template'
        ordering = ['student__registration_number']

    def __str__(self):
        return f"Face template - {self.student.registration_number}"

    @property
    def is_usable(self):
        return bool(self.is_active and self.consent_given and self.encoding)

    def withdraw_consent(self):
        self.is_active = False
        self.consent_given = False
        self.consent_withdrawn_at = timezone.now()
        self.save(update_fields=['is_active', 'consent_given', 'consent_withdrawn_at', 'updated_at'])
