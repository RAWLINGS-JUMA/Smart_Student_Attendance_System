import json

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView

from accounts.mixins import AdminRequiredMixin, role_required
from accounts.models import AuditLog
from attendance.services import AttendanceAnalyzer
from academics.models import Department, Programme, StudentCourse
from .forms import StudentForm
from .models import Student


def _log(request, action, obj, description):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action, model_name=obj.__class__.__name__, object_id=str(obj.pk),
        description=description, ip_address=request.META.get('REMOTE_ADDR'),
    )


class StudentListView(AdminRequiredMixin, ListView):
    model = Student
    template_name = 'admin_panel/students/list.html'
    context_object_name = 'students'
    paginate_by = 25

    def get_queryset(self):
        qs = Student.objects.select_related('user', 'department', 'programme')
        q = self.request.GET.get('q', '').strip()
        dept = self.request.GET.get('department', '').strip()
        prog = self.request.GET.get('programme', '').strip()
        year = self.request.GET.get('year', '').strip()
        if q:
            qs = qs.filter(
                Q(registration_number__icontains=q) | Q(student_id__icontains=q) |
                Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q) |
                Q(user__email__icontains=q)
            )
        if dept:
            qs = qs.filter(department_id=dept)
        if prog:
            qs = qs.filter(programme_id=prog)
        if year:
            qs = qs.filter(year_of_study=year)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'page_title': 'Students',
            'page_subtitle': 'Manage student records and profiles.',
            'q': self.request.GET.get('q', ''),
            'departments': Department.objects.all(),
            'programmes': Programme.objects.all(),
            'years': Student.YearOfStudy.choices,
            'dept_filter': self.request.GET.get('department', ''),
            'prog_filter': self.request.GET.get('programme', ''),
            'year_filter': self.request.GET.get('year', ''),
        })
        return ctx


class StudentCreateView(AdminRequiredMixin, CreateView):
    model = Student
    form_class = StudentForm
    template_name = 'admin_panel/students/form.html'
    success_url = reverse_lazy('students:student_list')

    def form_valid(self, form):
        messages.success(self.request, 'Student registered successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.CREATE, self.object, f'Registered student {self.object.registration_number}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Register Student', 'page_subtitle': 'Add a new student to the system.'})
        return ctx


class StudentUpdateView(AdminRequiredMixin, UpdateView):
    model = Student
    form_class = StudentForm
    template_name = 'admin_panel/students/form.html'
    success_url = reverse_lazy('students:student_list')

    def form_valid(self, form):
        messages.success(self.request, 'Student information updated successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.UPDATE, self.object, f'Updated student {self.object.registration_number}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Student', 'page_subtitle': f'Update record for {self.object.registration_number}.'})
        return ctx


@role_required('ADMIN')
def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related('user', 'department', 'programme'), pk=pk)
    face_template = getattr(student, 'facial_template', None)
    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    registrations = StudentCourse.objects.filter(student=student).select_related('course', 'semester', 'academic_year')
    from attendance.models import AttendanceRecord
    recent = AttendanceRecord.objects.filter(student=student).select_related(
        'class_session__course', 'class_session'
    ).order_by('-class_session__date')[:20]
    return render(request, 'admin_panel/students/detail.html', {
        'student': student, 'overall': overall, 'registrations': registrations, 'recent_attendance': recent,
        'face_template': face_template,
        'page_title': f'Student: {student.registration_number}',
        'page_subtitle': student.full_name,
    })


@role_required('ADMIN')
def student_toggle_active(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.is_active = not student.is_active
    student.save(update_fields=['is_active'])
    student.user.is_active_account = student.is_active
    student.user.is_active = student.is_active
    student.user.save(update_fields=['is_active_account', 'is_active'])
    status = 'activated' if student.is_active else 'deactivated'
    messages.success(request, f'Student {student.registration_number} has been {status}.')
    _log(request, AuditLog.Actions.UPDATE, student, f'{status.capitalize()} student {student.registration_number}.')
    return redirect('students:student_list')


@role_required('STUDENT')
def my_attendance(request):
    student = get_object_or_404(Student, user=request.user)
    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    from attendance.models import AttendanceRecord
    records = AttendanceRecord.objects.filter(student=student, is_submitted=True).select_related(
        'class_session__course', 'class_session__semester'
    ).order_by('-class_session__date')
    course_filter = request.GET.get('course', '').strip()
    if course_filter:
        records = records.filter(class_session__course_id=course_filter)
    registrations = StudentCourse.objects.filter(student=student).select_related('course')
    return render(request, 'student/my_attendance.html', {
        'student': student, 'overall': overall, 'records': records[:200], 'registrations': registrations,
        'course_filter': course_filter,
        'page_title': 'My Attendance', 'page_subtitle': 'View your attendance history and status.',
    })


@role_required('STUDENT')
def my_courses(request):
    student = get_object_or_404(Student, user=request.user)
    registrations = StudentCourse.objects.filter(student=student).select_related('course__department', 'semester', 'academic_year')
    analyzer = AttendanceAnalyzer()
    course_rows = []
    for reg in registrations:
        stat = analyzer.student_course_stats(student, reg.course, reg.semester, reg.academic_year)
        stat['semester'] = reg.semester
        stat['academic_year'] = reg.academic_year
        course_rows.append(stat)
    return render(request, 'student/my_courses.html', {
        'student': student, 'course_rows': course_rows,
        'page_title': 'My Courses', 'page_subtitle': 'Courses you are registered for and your attendance per course.',
    })


@role_required('STUDENT')
def my_analytics(request):
    student = get_object_or_404(Student, user=request.user)
    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    # semester comparison
    from academics.models import Semester
    semesters = Semester.objects.filter(student_registrations__student=student).distinct().order_by('academic_year__start_date', 'name')
    semester_stats = []
    for sem in semesters:
        stat = analyzer.student_overall_stats(student, semester=sem, academic_year=sem.academic_year)
        stat['semester'] = sem
        semester_stats.append(stat)
    labels = [s['course'].code for s in overall['courses']]
    values = [s['percentage'] for s in overall['courses']]
    return render(request, 'student/my_analytics.html', {
        'student': student, 'overall': overall, 'semester_stats': semester_stats,
        'chart_labels': json.dumps(labels), 'chart_values': json.dumps(values),
        'page_title': 'Attendance Analytics', 'page_subtitle': 'Visual overview of your attendance performance.',
    })
