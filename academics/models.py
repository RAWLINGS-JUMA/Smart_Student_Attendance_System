from django.conf import settings
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Programme(models.Model):
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='programmes')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        unique_together = ('name', 'department')

    def __str__(self):
        return f"{self.code} - {self.name}"


class AcademicYear(models.Model):
    name = models.CharField(max_length=20, unique=True, help_text='e.g. 2025/2026')
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_current:
            AcademicYear.objects.exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)


class Semester(models.Model):
    class Names(models.TextChoices):
        SEM1 = 'SEM1', 'Semester 1'
        SEM2 = 'SEM2', 'Semester 2'
        SEM3 = 'SEM3', 'Semester 3'

    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='semesters')
    name = models.CharField(max_length=10, choices=Names.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-academic_year__start_date', 'name']
        unique_together = ('academic_year', 'name')

    def __str__(self):
        return f"{self.academic_year.name} - {self.get_name_display()}"

    def save(self, *args, **kwargs):
        if self.is_current:
            Semester.objects.exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='courses')
    credit_hours = models.PositiveIntegerField(default=3)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.title}"


class CourseAssignment(models.Model):
    """Assigns a lecturer to a course for a specific semester."""
    lecturer = models.ForeignKey('lecturers.Lecturer', on_delete=models.CASCADE, related_name='course_assignments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='course_assignments')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='course_assignments')
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('lecturer', 'course', 'semester', 'academic_year')
        ordering = ['-academic_year__start_date', 'course__code']

    def __str__(self):
        return f"{self.lecturer} - {self.course.code} ({self.semester})"


class StudentCourse(models.Model):
    """Registers a student for a course in a semester."""
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='course_registrations')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='student_registrations')
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='student_registrations')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='student_registrations')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course', 'semester', 'academic_year')
        ordering = ['course__code']

    def __str__(self):
        return f"{self.student.registration_number} - {self.course.code}"


class ClassSession(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sessions')
    lecturer = models.ForeignKey('lecturers.Lecturer', on_delete=models.PROTECT, related_name='sessions')
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='sessions')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='sessions')
    venue = models.CharField(max_length=100)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-start_time']
        indexes = [
            models.Index(fields=['date', 'lecturer']),
            models.Index(fields=['course', 'date']),
        ]

    def __str__(self):
        return f"{self.course.code} - {self.date} {self.start_time}"

    @property
    def is_cancelled(self):
        return self.status == self.Status.CANCELLED

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError('End time must be after start time.')

    def has_conflict(self):
        """Detect conflicting sessions for same lecturer or venue at same time."""
        qs = ClassSession.objects.filter(date=self.date, status=self.Status.SCHEDULED)
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        time_overlap = qs.filter(start_time__lt=self.end_time, end_time__gt=self.start_time)
        lecturer_conflict = time_overlap.filter(lecturer=self.lecturer).exists()
        venue_conflict = time_overlap.filter(venue__iexact=self.venue.strip()).exists() if self.venue else False
        return lecturer_conflict or venue_conflict
