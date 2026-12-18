from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'registration_number', 'user', 'department', 'programme', 'year_of_study', 'is_active')
    list_filter = ('department', 'programme', 'year_of_study', 'is_active')
    search_fields = ('student_id', 'registration_number', 'user__first_name', 'user__last_name', 'user__username')
