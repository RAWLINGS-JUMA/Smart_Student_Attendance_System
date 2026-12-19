from django.contrib import messages
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, CreateView, UpdateView

from accounts.mixins import AdminRequiredMixin, role_required
from accounts.models import AuditLog
from .forms import (DepartmentForm, ProgrammeForm, AcademicYearForm, SemesterForm, CourseForm,
                    CourseAssignmentForm, StudentCourseForm, ClassSessionForm)
from .models import (Department, Programme, AcademicYear, Semester, Course,
                     CourseAssignment, StudentCourse, ClassSession)


def _log(request, action, obj, description):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action, model_name=obj.__class__.__name__, object_id=str(obj.pk),
        description=description,
        ip_address=request.META.get('REMOTE_ADDR'),
    )


# ---------- Department ----------
class DepartmentListView(AdminRequiredMixin, ListView):
    model = Department
    template_name = 'admin_panel/departments/list.html'
    context_object_name = 'departments'

    def get_queryset(self):
        q = self.request.GET.get('q', '').strip()
        qs = Department.objects.annotate(num_students=Count('students'), num_courses=Count('courses'))
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(code__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Departments', 'page_subtitle': 'Manage academic departments.', 'q': self.request.GET.get('q', '')})
        return ctx


class DepartmentCreateView(AdminRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'admin_panel/departments/form.html'
    success_url = reverse_lazy('academics:department_list')

    def form_valid(self, form):
        messages.success(self.request, 'Department created successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.CREATE, self.object, f'Created department {self.object.code}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Add Department', 'page_subtitle': 'Create a new department.'})
        return ctx


class DepartmentUpdateView(AdminRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'admin_panel/departments/form.html'
    success_url = reverse_lazy('academics:department_list')

    def form_valid(self, form):
        messages.success(self.request, 'Department updated successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.UPDATE, self.object, f'Updated department {self.object.code}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Department', 'page_subtitle': f'Update {self.object.name}.'})
        return ctx


@role_required('ADMIN')
def department_delete(request, pk):
    obj = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        try:
            code = obj.code
            obj.delete()
            AuditLog.objects.create(actor=request.user, action=AuditLog.Actions.DELETE, model_name='Department',
                                    object_id=str(pk), description=f'Deleted department {code}.',
                                    ip_address=request.META.get('REMOTE_ADDR'))
            messages.success(request, 'Department deleted.')
        except Exception:
            messages.error(request, 'Cannot delete department because it has related records.')
        return redirect('academics:department_list')
    return render(request, 'admin_panel/confirm_delete.html', {
        'object': obj, 'page_title': 'Delete Department',
        'page_subtitle': f'Confirm deletion of {obj.name}.', 'cancel_url': reverse_lazy('academics:department_list')
    })


# ---------- Programme ----------
class ProgrammeListView(AdminRequiredMixin, ListView):
    model = Programme
    template_name = 'admin_panel/programmes/list.html'
    context_object_name = 'programmes'

    def get_queryset(self):
        q = self.request.GET.get('q', '').strip()
        qs = Programme.objects.select_related('department')
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(code__icontains=q) | Q(department__name__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Programmes', 'page_subtitle': 'Manage academic programmes.', 'q': self.request.GET.get('q', '')})
        return ctx


class ProgrammeCreateView(AdminRequiredMixin, CreateView):
    model = Programme
    form_class = ProgrammeForm
    template_name = 'admin_panel/programmes/form.html'
    success_url = reverse_lazy('academics:programme_list')

    def form_valid(self, form):
        messages.success(self.request, 'Programme created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Add Programme', 'page_subtitle': 'Create a new programme.'})
        return ctx


class ProgrammeUpdateView(AdminRequiredMixin, UpdateView):
    model = Programme
    form_class = ProgrammeForm
    template_name = 'admin_panel/programmes/form.html'
    success_url = reverse_lazy('academics:programme_list')

    def form_valid(self, form):
        messages.success(self.request, 'Programme updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Programme', 'page_subtitle': f'Update {self.object.name}.'})
        return ctx


@role_required('ADMIN')
def programme_delete(request, pk):
    obj = get_object_or_404(Programme, pk=pk)
    if request.method == 'POST':
        try:
            obj.delete()
            messages.success(request, 'Programme deleted.')
        except Exception:
            messages.error(request, 'Cannot delete programme because it has related records.')
        return redirect('academics:programme_list')
    return render(request, 'admin_panel/confirm_delete.html', {
        'object': obj, 'page_title': 'Delete Programme', 'page_subtitle': f'Confirm deletion of {obj.name}.',
        'cancel_url': reverse_lazy('academics:programme_list')
    })


# ---------- Academic Year ----------
class AcademicYearListView(AdminRequiredMixin, ListView):
    model = AcademicYear
    template_name = 'admin_panel/academic_years/list.html'
    context_object_name = 'years'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Academic Years', 'page_subtitle': 'Manage academic years.'})
        return ctx


class AcademicYearCreateView(AdminRequiredMixin, CreateView):
    model = AcademicYear
    form_class = AcademicYearForm
    template_name = 'admin_panel/academic_years/form.html'
    success_url = reverse_lazy('academics:academic_year_list')

    def form_valid(self, form):
        messages.success(self.request, 'Academic year created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Add Academic Year', 'page_subtitle': 'Create a new academic year.'})
        return ctx


class AcademicYearUpdateView(AdminRequiredMixin, UpdateView):
    model = AcademicYear
    form_class = AcademicYearForm
    template_name = 'admin_panel/academic_years/form.html'
    success_url = reverse_lazy('academics:academic_year_list')

    def form_valid(self, form):
        messages.success(self.request, 'Academic year updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Academic Year', 'page_subtitle': f'Update {self.object.name}.'})
        return ctx


# ---------- Semester ----------
class SemesterListView(AdminRequiredMixin, ListView):
    model = Semester
    template_name = 'admin_panel/semesters/list.html'
    context_object_name = 'semesters'

    def get_queryset(self):
        return Semester.objects.select_related('academic_year')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Semesters', 'page_subtitle': 'Manage semesters.'})
        return ctx


class SemesterCreateView(AdminRequiredMixin, CreateView):
    model = Semester
    form_class = SemesterForm
    template_name = 'admin_panel/semesters/form.html'
    success_url = reverse_lazy('academics:semester_list')

    def form_valid(self, form):
        messages.success(self.request, 'Semester created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Add Semester', 'page_subtitle': 'Create a new semester.'})
        return ctx


class SemesterUpdateView(AdminRequiredMixin, UpdateView):
    model = Semester
    form_class = SemesterForm
    template_name = 'admin_panel/semesters/form.html'
    success_url = reverse_lazy('academics:semester_list')

    def form_valid(self, form):
        messages.success(self.request, 'Semester updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Semester', 'page_subtitle': f'Update {self.object}.'})
        return ctx


# ---------- Course ----------
class CourseListView(AdminRequiredMixin, ListView):
    model = Course
    template_name = 'admin_panel/courses/list.html'
    context_object_name = 'courses'
    paginate_by = 25

    def get_queryset(self):
        q = self.request.GET.get('q', '').strip()
        dept = self.request.GET.get('department', '').strip()
        qs = Course.objects.select_related('department').annotate(num_students=Count('student_registrations', distinct=True))
        if q:
            qs = qs.filter(Q(code__icontains=q) | Q(title__icontains=q))
        if dept:
            qs = qs.filter(department_id=dept)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Courses', 'page_subtitle': 'Manage courses offered.',
                    'q': self.request.GET.get('q', ''), 'departments': Department.objects.all(),
                    'dept_filter': self.request.GET.get('department', '')})
        return ctx


class CourseCreateView(AdminRequiredMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = 'admin_panel/courses/form.html'
    success_url = reverse_lazy('academics:course_list')

    def form_valid(self, form):
        messages.success(self.request, 'Course created successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Add Course', 'page_subtitle': 'Create a new course.'})
        return ctx


class CourseUpdateView(AdminRequiredMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = 'admin_panel/courses/form.html'
    success_url = reverse_lazy('academics:course_list')

    def form_valid(self, form):
        messages.success(self.request, 'Course updated successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Course', 'page_subtitle': f'Update {self.object.code}.'})
        return ctx


@role_required('ADMIN')
def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related('department'), pk=pk)
    assignments = course.assignments.select_related('lecturer__user', 'semester', 'academic_year')
    registrations = course.student_registrations.select_related('student__user', 'semester', 'academic_year')
    sessions = course.sessions.select_related('lecturer__user').order_by('-date')[:20]
    return render(request, 'admin_panel/courses/detail.html', {
        'course': course, 'assignments': assignments, 'registrations': registrations, 'sessions': sessions,
        'page_title': f'Course: {course.code}', 'page_subtitle': course.title,
    })


# ---------- Course Assignments ----------
class CourseAssignmentListView(AdminRequiredMixin, ListView):
    model = CourseAssignment
    template_name = 'admin_panel/assignments/list.html'
    context_object_name = 'assignments'
    paginate_by = 30

    def get_queryset(self):
        qs = CourseAssignment.objects.select_related('lecturer__user', 'course', 'semester', 'academic_year')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(course__code__icontains=q) | Q(course__title__icontains=q) | Q(lecturer__staff_id__icontains=q) | Q(lecturer__user__first_name__icontains=q) | Q(lecturer__user__last_name__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Course Assignments', 'page_subtitle': 'Assign lecturers to courses.', 'q': self.request.GET.get('q', '')})
        return ctx


class CourseAssignmentCreateView(AdminRequiredMixin, CreateView):
    model = CourseAssignment
    form_class = CourseAssignmentForm
    template_name = 'admin_panel/assignments/form.html'
    success_url = reverse_lazy('academics:assignment_list')

    def form_valid(self, form):
        messages.success(self.request, 'Lecturer assigned to course successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Assign Lecturer to Course', 'page_subtitle': 'Create a course assignment.'})
        return ctx


@role_required('ADMIN')
def assignment_delete(request, pk):
    obj = get_object_or_404(CourseAssignment, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Course assignment removed.')
        return redirect('academics:assignment_list')
    return render(request, 'admin_panel/confirm_delete.html', {
        'object': obj, 'page_title': 'Remove Assignment', 'page_subtitle': 'Confirm removal of this assignment.',
        'cancel_url': reverse_lazy('academics:assignment_list')
    })


# ---------- Student Course Registrations ----------
class StudentCourseListView(AdminRequiredMixin, ListView):
    model = StudentCourse
    template_name = 'admin_panel/registrations/list.html'
    context_object_name = 'registrations'
    paginate_by = 30

    def get_queryset(self):
        qs = StudentCourse.objects.select_related('student__user', 'course', 'semester', 'academic_year')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(student__registration_number__icontains=q) | Q(student__user__first_name__icontains=q) | Q(course__code__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Course Registrations', 'page_subtitle': 'Register students for courses.', 'q': self.request.GET.get('q', '')})
        return ctx


class StudentCourseCreateView(AdminRequiredMixin, CreateView):
    model = StudentCourse
    form_class = StudentCourseForm
    template_name = 'admin_panel/registrations/form.html'
    success_url = reverse_lazy('academics:student_course_list')

    def form_valid(self, form):
        messages.success(self.request, 'Student registered for course successfully.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Register Student for Course', 'page_subtitle': 'Create a course registration.'})
        return ctx


@role_required('ADMIN')
def student_course_delete(request, pk):
    obj = get_object_or_404(StudentCourse, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Course registration removed.')
        return redirect('academics:student_course_list')
    return render(request, 'admin_panel/confirm_delete.html', {
        'object': obj, 'page_title': 'Remove Registration', 'page_subtitle': 'Confirm removal of this registration.',
        'cancel_url': reverse_lazy('academics:student_course_list')
    })


# ---------- Class Sessions ----------
class ClassSessionListView(AdminRequiredMixin, ListView):
    model = ClassSession
    template_name = 'admin_panel/sessions/list.html'
    context_object_name = 'sessions'
    paginate_by = 30

    def get_queryset(self):
        qs = ClassSession.objects.select_related('course', 'lecturer__user', 'semester', 'academic_year')
        q = self.request.GET.get('q', '').strip()
        status = self.request.GET.get('status', '').strip()
        if q:
            qs = qs.filter(Q(course__code__icontains=q) | Q(course__title__icontains=q) | Q(venue__icontains=q) | Q(lecturer__staff_id__icontains=q))
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Class Sessions', 'page_subtitle': 'Manage scheduled class sessions.',
                    'q': self.request.GET.get('q', ''), 'status_filter': self.request.GET.get('status', ''),
                    'statuses': ClassSession.Status.choices})
        return ctx


class ClassSessionCreateView(AdminRequiredMixin, CreateView):
    model = ClassSession
    form_class = ClassSessionForm
    template_name = 'admin_panel/sessions/form.html'
    success_url = reverse_lazy('academics:session_list')

    def form_valid(self, form):
        session = form.save(commit=False)
        session.full_clean()
        if session.has_conflict():
            form.add_error(None, 'Scheduling conflict: the lecturer or venue is already booked for this time.')
            return self.form_invalid(form)
        messages.success(self.request, 'Class session created successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.CREATE, self.object, f'Created session {self.object}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Schedule Class Session', 'page_subtitle': 'Create a new class session.'})
        return ctx


class ClassSessionUpdateView(AdminRequiredMixin, UpdateView):
    model = ClassSession
    form_class = ClassSessionForm
    template_name = 'admin_panel/sessions/form.html'
    success_url = reverse_lazy('academics:session_list')

    def form_valid(self, form):
        session = form.save(commit=False)
        session.full_clean()
        if session.has_conflict():
            form.add_error(None, 'Scheduling conflict: the lecturer or venue is already booked for this time.')
            return self.form_invalid(form)
        messages.success(self.request, 'Class session updated successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.UPDATE, self.object, f'Updated session {self.object}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Class Session', 'page_subtitle': f'Update session for {self.object.course.code}.'})
        return ctx


@role_required('ADMIN')
def session_cancel(request, pk):
    session = get_object_or_404(ClassSession, pk=pk)
    if request.method == 'POST':
        session.status = ClassSession.Status.CANCELLED
        session.save(update_fields=['status'])
        _log(request, AuditLog.Actions.UPDATE, session, f'Cancelled session {session}.')
        messages.success(request, 'Class session cancelled.')
        return redirect('academics:session_list')
    return render(request, 'admin_panel/confirm_delete.html', {
        'object': session, 'page_title': 'Cancel Session',
        'page_subtitle': 'Confirm cancellation of this class session.',
        'cancel_url': reverse_lazy('academics:session_list'),
        'confirm_label': 'Cancel Session',
        'confirm_message': 'Are you sure you want to cancel this session? Cancelled sessions are excluded from attendance calculations.'
    })


# ---------- Lecturer-facing ----------
@role_required('LECTURER')
def my_courses(request):
    from lecturers.models import Lecturer
    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, 'Your lecturer profile is not set up. Contact the administrator.')
        assignments = CourseAssignment.objects.none()
    else:
        assignments = CourseAssignment.objects.filter(lecturer=lecturer).select_related('course__department', 'semester', 'academic_year')
    return render(request, 'lecturer/my_courses.html', {
        'assignments': assignments, 'page_title': 'My Courses', 'page_subtitle': 'Courses assigned to you.'
    })


@role_required('LECTURER')
def my_timetable(request):
    from lecturers.models import Lecturer
    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, 'Your lecturer profile is not set up. Contact the administrator.')
        sessions = ClassSession.objects.none()
    else:
        sessions = ClassSession.objects.filter(lecturer=lecturer).select_related('course', 'semester', 'academic_year').order_by('-date', 'start_time')
    status = request.GET.get('status', '')
    if status:
        sessions = sessions.filter(status=status)
    return render(request, 'lecturer/timetable.html', {
        'sessions': sessions, 'page_title': 'Class Timetable', 'page_subtitle': 'Your scheduled class sessions.',
        'status_filter': status, 'statuses': ClassSession.Status.choices,
    })
