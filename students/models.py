from django.conf import settings
from django.db import models
from academics.models import Department, Programme


def student_photo_path(instance, filename):
    return f"students/{instance.registration_number}/{filename}"


class Student(models.Model):
    class YearOfStudy(models.IntegerChoices):
        YEAR1 = 1, 'Year 1'
        YEAR2 = 2, 'Year 2'
        YEAR3 = 3, 'Year 3'
        YEAR4 = 4, 'Year 4'
        YEAR5 = 5, 'Year 5'
        YEAR6 = 6, 'Year 6'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True, editable=False)
    registration_number = models.CharField(max_length=50, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='students')
    programme = models.ForeignKey(Programme, on_delete=models.PROTECT, related_name='students')
    year_of_study = models.PositiveSmallIntegerField(choices=YearOfStudy.choices, default=1)
    phone_number = models.CharField(max_length=30, blank=True)
    photo = models.ImageField(upload_to=student_photo_path, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['registration_number']

    def __str__(self):
        return f"{self.registration_number} - {self.user.get_full_name() or self.user.username}"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def email(self):
        return self.user.email

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = self._generate_student_id()
        # keep phone in sync
        if self.phone_number and not self.user.phone_number:
            self.user.phone_number = self.phone_number
            self.user.save(update_fields=['phone_number'])
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_student_id():
        from django.utils import timezone
        year = timezone.now().year
        prefix = f"STU-{year}-"
        last = Student.objects.filter(student_id__startswith=prefix).order_by('-student_id').first()
        if last:
            try:
                seq = int(last.student_id.split('-')[-1]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1
        return f"{prefix}{seq:04d}"
