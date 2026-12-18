from django.conf import settings
from django.db import models
from django.utils import timezone


class Notification(models.Model):
    class Types(models.TextChoices):
        WARNING = 'WARNING', 'Attendance Warning'
        CRITICAL = 'CRITICAL', 'Critical Attendance'
        INFO = 'INFO', 'Information'
        SUBMISSION = 'SUBMISSION', 'Attendance Submission'
        SCHEDULE = 'SCHEDULE', 'Schedule Change'
        CORRECTION = 'CORRECTION', 'Record Correction'
        ANNOUNCEMENT = 'ANNOUNCEMENT', 'Announcement'

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=Types.choices, default=Types.INFO)
    is_read = models.BooleanField(default=False)
    link = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient} - {self.title}"

    def mark_read(self):
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
