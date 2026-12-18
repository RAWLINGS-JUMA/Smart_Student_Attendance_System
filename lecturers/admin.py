from django.contrib import admin
from .models import Lecturer


@admin.register(Lecturer)
class LecturerAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'user', 'department', 'is_active')
    list_filter = ('department', 'is_active')
    search_fields = ('staff_id', 'user__first_name', 'user__last_name', 'user__username')
