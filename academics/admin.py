from django.contrib import admin
from .models import Department, Programme, AcademicYear, Semester, Course, CourseAssignment, StudentCourse, ClassSession


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')


@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department')
    list_filter = ('department',)
    search_fields = ('code', 'name')


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_current')
    list_filter = ('is_current',)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_year', 'start_date', 'end_date', 'is_current')
    list_filter = ('academic_year', 'is_current')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'department', 'credit_hours', 'is_active')
    list_filter = ('department', 'is_active')
    search_fields = ('code', 'title')


@admin.register(CourseAssignment)
class CourseAssignmentAdmin(admin.ModelAdmin):
    list_display = ('lecturer', 'course', 'semester', 'academic_year')
    list_filter = ('academic_year', 'semester')


@admin.register(StudentCourse)
class StudentCourseAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'semester', 'academic_year')
    list_filter = ('academic_year', 'semester', 'course')


@admin.register(ClassSession)
class ClassSessionAdmin(admin.ModelAdmin):
    list_display = ('course', 'lecturer', 'date', 'start_time', 'end_time', 'venue', 'status')
    list_filter = ('status', 'date', 'course')
    search_fields = ('course__code', 'course__title', 'venue')
