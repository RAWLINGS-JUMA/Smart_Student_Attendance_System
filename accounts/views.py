import json

from django.contrib import messages
from django.contrib.auth import login, views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, CreateView, UpdateView

from attendance.services import AttendanceAnalyzer
from notifications.models import Notification
from .forms import LoginForm, UserCreateForm, UserUpdateForm, ProfileForm, StyledPasswordChangeForm, SystemSettingForm
from .mixins import AdminRequiredMixin, role_required
from .models import User, SystemSetting, AuditLog


def _log(actor, action, model_name, object_id='', description='', request=None):
    ip = None
    if request:
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = xff.split(',')[0] if xff else request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        actor=actor if actor and actor.is_authenticated else None,
        action=action,
        model_name=model_name,
        object_id=str(object_id),
        description=description,
        ip_address=ip,
    )


class CustomLoginView(auth_views.LoginView):
    template_name = 'authentication/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().get_full_name() or form.get_user().username}.')
        response = super().form_valid(form)
        _log(self.request.user, AuditLog.Actions.LOGIN, 'User', self.request.user.pk, 'User logged in.', self.request)
        return response


class CustomPasswordChangeView(auth_views.PasswordChangeView):
    template_name = 'authentication/password_change.html'
    form_class = StyledPasswordChangeForm
    success_url = reverse_lazy('accounts:password_change_done')

    def form_valid(self, form):
        messages.success(self.request, 'Your password was changed successfully.')
        return super().form_valid(form)


@login_required
def dashboard(request):
    user = request.user
    if user.is_admin:
        return _admin_dashboard(request)
    if user.is_lecturer:
        return _lecturer_dashboard(request)
    if user.is_student:
        return _student_dashboard(request)
    messages.info(request, 'Your account role is not configured. Please contact the administrator.')
    return render(request, 'admin_panel/dashboard.html', {'summary': {}})


def _admin_dashboard(request):
    from students.models import Student
    from lecturers.models import Lecturer
    from academics.models import Course, Department, ClassSession
    from attendance.models import AttendanceRecord

    analyzer = AttendanceAnalyzer()
    summary = analyzer.dashboard_summary()
    poor = analyzer.poor_attendance_students()[:10]

    # recent activity
    recent_logs = AuditLog.objects.select_related('actor')[:10]
    recent_attendance = AttendanceRecord.objects.filter(is_submitted=True).select_related(
        'student__user', 'class_session__course'
    ).order_by('-submitted_at')[:8]

    # Department stats
    dept_stats = []
    for dept in Department.objects.all():
        student_count = Student.objects.filter(department=dept, is_active=True).count()
        dept_poor = len([p for p in poor if p['student'].department_id == dept.id])
        dept_stats.append({'department': dept, 'student_count': student_count, 'poor_count': dept_poor})

    # attendance trend (last 7 days submissions grouped by date)
    from django.db.models.functions import TruncDate
    trend_qs = (AttendanceRecord.objects.filter(is_submitted=True, submitted_at__isnull=False)
                .annotate(day=TruncDate('submitted_at'))
                .values('day')
                .annotate(
                    total=Count('id'),
                    present=Count('id', filter=Q(status__in=['PRESENT', 'LATE'])),
                )
                .order_by('day')[:14])
    trend_labels = [t['day'].strftime('%d %b') for t in trend_qs if t['day']]
    trend_values = [round((t['present'] / t['total']) * 100, 1) if t['total'] else 0 for t in trend_qs]

    context = {
        'summary': summary,
        'poor_students': poor,
        'recent_logs': recent_logs,
        'recent_attendance': recent_attendance,
        'dept_stats': dept_stats,
        'trend_labels': json.dumps(trend_labels),
        'trend_values': json.dumps(trend_values),
        'page_title': 'Administrator Dashboard',
        'page_subtitle': 'Overview of the Smart Student Attendance System.',
    }
    return render(request, 'admin_panel/dashboard.html', context)


def _lecturer_dashboard(request):
    from lecturers.models import Lecturer
    from academics.models import CourseAssignment, ClassSession
    from attendance.models import AttendanceRecord

    try:
        lecturer = request.user.lecturer_profile
    except Lecturer.DoesNotExist:
        messages.error(request, 'Your lecturer profile is not set up. Contact the administrator.')
        return render(request, 'lecturer/dashboard.html', {
            'page_title': 'Lecturer Dashboard',
            'page_subtitle': 'Your lecturer profile is not set up yet.',
            'assignments': [],
            'todays_sessions': [],
            'upcoming_sessions': [],
            'pending_sessions': [],
            'recent_attendance': [],
            'course_stats': [],
        })

    today = timezone.localdate()
    assignments = CourseAssignment.objects.filter(lecturer=lecturer).select_related('course', 'semester', 'academic_year')
    courses = [a.course for a in assignments]
    todays_sessions = ClassSession.objects.filter(lecturer=lecturer, date=today).exclude(
        status=ClassSession.Status.CANCELLED
    ).select_related('course', 'semester')
    upcoming = ClassSession.objects.filter(lecturer=lecturer, date__gt=today, status=ClassSession.Status.SCHEDULED).select_related('course').order_by('date', 'start_time')[:6]
    pending = ClassSession.objects.filter(
        lecturer=lecturer, status=ClassSession.Status.SCHEDULED, date__lte=today
    ).exclude(attendance_records__is_submitted=True).select_related('course').distinct()[:6]
    recent = AttendanceRecord.objects.filter(
        recorded_by=request.user, is_submitted=True
    ).select_related('student__user', 'class_session__course').order_by('-submitted_at')[:8]

    # course stats
    analyzer = AttendanceAnalyzer()
    course_stats = []
    for a in assignments[:6]:
        stat = analyzer.course_stats(a.course, semester=a.semester, academic_year=a.academic_year)
        course_stats.append(stat)

    context = {
        'lecturer': lecturer,
        'assignments': assignments,
        'todays_sessions': todays_sessions,
        'upcoming_sessions': upcoming,
        'pending_sessions': pending,
        'recent_attendance': recent,
        'course_stats': course_stats,
        'page_title': 'Lecturer Dashboard',
        'page_subtitle': f'Welcome, {lecturer.full_name}. Here is your teaching overview.',
    }
    return render(request, 'lecturer/dashboard.html', context)


def _student_dashboard(request):
    from students.models import Student
    from academics.models import StudentCourse
    from attendance.models import AttendanceRecord

    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Your student profile is not set up. Contact the administrator.')
        return render(request, 'student/dashboard.html', {'page_title': 'Student Dashboard'})

    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    regs = StudentCourse.objects.filter(student=student).select_related('course', 'semester', 'academic_year')
    recent = AttendanceRecord.objects.filter(student=student, is_submitted=True).select_related(
        'class_session__course'
    ).order_by('-class_session__date', '-created_at')[:10]

    # warnings
    warnings = [c for c in overall['courses'] if c['classification'] in ('Warning', 'Critical') and c['total_sessions'] > 0]

    context = {
        'student': student,
        'overall': overall,
        'registrations': regs,
        'recent_attendance': recent,
        'warnings': warnings,
        'page_title': 'Student Dashboard',
        'page_subtitle': f'Welcome, {student.full_name}. Track your attendance here.',
    }
    return render(request, 'student/dashboard.html', context)


@login_required
def profile_view(request):
    context = {'page_title': 'My Profile', 'page_subtitle': 'View your account information.'}
    if request.user.is_student and hasattr(request.user, 'student_profile'):
        context['student'] = request.user.student_profile
        context['face_template'] = getattr(request.user.student_profile, 'facial_template', None)
    if request.user.is_lecturer and hasattr(request.user, 'lecturer_profile'):
        context['lecturer'] = request.user.lecturer_profile
    return render(request, 'authentication/profile.html', context)


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            # sync phone to profile
            if hasattr(request.user, 'student_profile'):
                sp = request.user.student_profile
                sp.phone_number = request.user.phone_number
                sp.save(update_fields=['phone_number'])
            if hasattr(request.user, 'lecturer_profile'):
                lp = request.user.lecturer_profile
                lp.phone_number = request.user.phone_number
                lp.save(update_fields=['phone_number'])
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'authentication/profile_edit.html', {
        'form': form, 'page_title': 'Edit Profile', 'page_subtitle': 'Update your personal information.'
    })


# ---- Admin: User management ----

class UserListView(AdminRequiredMixin, ListView):
    model = User
    template_name = 'admin_panel/users/list.html'
    context_object_name = 'users'
    paginate_by = 25

    def get_queryset(self):
        qs = User.objects.all().order_by('-date_joined')
        q = self.request.GET.get('q', '').strip()
        role = self.request.GET.get('role', '').strip()
        if q:
            qs = qs.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q))
        if role:
            qs = qs.filter(role=role)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'User Management', 'page_subtitle': 'Manage system user accounts and roles.',
                    'q': self.request.GET.get('q', ''), 'role_filter': self.request.GET.get('role', ''),
                    'roles': User.Roles.choices})
        return ctx


class UserCreateView(AdminRequiredMixin, CreateView):
    model = User
    form_class = UserCreateForm
    template_name = 'admin_panel/users/form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        messages.success(self.request, 'User account created successfully.')
        response = super().form_valid(form)
        _log(self.request.user, AuditLog.Actions.CREATE, 'User', self.object.pk, f'Created user {self.object.username}.', self.request)
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Create User', 'page_subtitle': 'Add a new system user account.'})
        return ctx


class UserUpdateView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'admin_panel/users/form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        messages.success(self.request, 'User account updated successfully.')
        response = super().form_valid(form)
        _log(self.request.user, AuditLog.Actions.UPDATE, 'User', self.object.pk, f'Updated user {self.object.username}.', self.request)
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit User', 'page_subtitle': f'Update account for {self.object.username}.'})
        return ctx


@role_required('ADMIN')
def user_toggle_active(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if user_obj == request.user:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('accounts:user_list')
    user_obj.is_active_account = not user_obj.is_active_account
    user_obj.is_active = user_obj.is_active_account
    user_obj.save(update_fields=['is_active_account', 'is_active'])
    status = 'activated' if user_obj.is_active_account else 'deactivated'
    messages.success(request, f'User {user_obj.username} has been {status}.')
    _log(request.user, AuditLog.Actions.UPDATE, 'User', user_obj.pk, f'{status.capitalize()} user {user_obj.username}.', request)
    return redirect('accounts:user_list')


@role_required('ADMIN')
def system_settings_view(request):
    settings_obj = SystemSetting.get_settings()
    if request.method == 'POST':
        form = SystemSettingForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            _log(request.user, AuditLog.Actions.UPDATE, 'SystemSetting', settings_obj.pk,
                 f'Updated system settings: university name "{settings_obj.university_name}" and attendance thresholds.', request)
            messages.success(request, 'System settings updated successfully.')
            return redirect('accounts:system_settings')
    else:
        form = SystemSettingForm(instance=settings_obj)
    return render(request, 'admin_panel/settings.html', {
        'form': form, 'page_title': 'System Settings', 'page_subtitle': 'Manage system settings.'
    })


class AuditLogListView(AdminRequiredMixin, ListView):
    model = AuditLog
    template_name = 'admin_panel/audit_logs.html'
    context_object_name = 'logs'
    paginate_by = 50

    def get_queryset(self):
        qs = AuditLog.objects.select_related('actor').all()
        q = self.request.GET.get('q', '').strip()
        action = self.request.GET.get('action', '').strip()
        if q:
            qs = qs.filter(Q(description__icontains=q) | Q(model_name__icontains=q) | Q(actor__username__icontains=q))
        if action:
            qs = qs.filter(action=action)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Audit Logs', 'page_subtitle': 'Track important system actions and changes.',
                    'q': self.request.GET.get('q', ''), 'action_filter': self.request.GET.get('action', ''),
                    'actions': AuditLog.Actions.choices})
        return ctx
