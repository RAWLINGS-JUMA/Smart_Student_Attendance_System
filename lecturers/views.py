from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView

from accounts.mixins import AdminRequiredMixin, role_required
from accounts.models import AuditLog
from academics.models import Department, CourseAssignment
from .forms import LecturerForm
from .models import Lecturer


def _log(request, action, obj, description):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action, model_name=obj.__class__.__name__, object_id=str(obj.pk),
        description=description, ip_address=request.META.get('REMOTE_ADDR'),
    )


class LecturerListView(AdminRequiredMixin, ListView):
    model = Lecturer
    template_name = 'admin_panel/lecturers/list.html'
    context_object_name = 'lecturers'
    paginate_by = 25

    def get_queryset(self):
        qs = Lecturer.objects.select_related('user', 'department')
        q = self.request.GET.get('q', '').strip()
        dept = self.request.GET.get('department', '').strip()
        if q:
            qs = qs.filter(
                Q(staff_id__icontains=q) | Q(user__first_name__icontains=q) |
                Q(user__last_name__icontains=q) | Q(user__email__icontains=q)
            )
        if dept:
            qs = qs.filter(department_id=dept)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'page_title': 'Lecturers',
            'page_subtitle': 'Manage lecturer records and assignments.',
            'q': self.request.GET.get('q', ''),
            'departments': Department.objects.all(),
            'dept_filter': self.request.GET.get('department', ''),
        })
        return ctx


class LecturerCreateView(AdminRequiredMixin, CreateView):
    model = Lecturer
    form_class = LecturerForm
    template_name = 'admin_panel/lecturers/form.html'
    success_url = reverse_lazy('lecturers:lecturer_list')

    def form_valid(self, form):
        messages.success(self.request, 'Lecturer registered successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.CREATE, self.object, f'Registered lecturer {self.object.staff_id}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Register Lecturer', 'page_subtitle': 'Add a new lecturer to the system.'})
        return ctx


class LecturerUpdateView(AdminRequiredMixin, UpdateView):
    model = Lecturer
    form_class = LecturerForm
    template_name = 'admin_panel/lecturers/form.html'
    success_url = reverse_lazy('lecturers:lecturer_list')

    def form_valid(self, form):
        messages.success(self.request, 'Lecturer information updated successfully.')
        resp = super().form_valid(form)
        _log(self.request, AuditLog.Actions.UPDATE, self.object, f'Updated lecturer {self.object.staff_id}.')
        return resp

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({'page_title': 'Edit Lecturer', 'page_subtitle': f'Update record for {self.object.staff_id}.'})
        return ctx


@role_required('ADMIN')
def lecturer_detail(request, pk):
    lecturer = get_object_or_404(Lecturer.objects.select_related('user', 'department'), pk=pk)
    assignments = CourseAssignment.objects.filter(lecturer=lecturer).select_related('course', 'semester', 'academic_year')
    return render(request, 'admin_panel/lecturers/detail.html', {
        'lecturer': lecturer, 'assignments': assignments,
        'page_title': f'Lecturer: {lecturer.staff_id}', 'page_subtitle': lecturer.full_name,
    })


@role_required('ADMIN')
def lecturer_toggle_active(request, pk):
    lecturer = get_object_or_404(Lecturer, pk=pk)
    lecturer.is_active = not lecturer.is_active
    lecturer.save(update_fields=['is_active'])
    lecturer.user.is_active_account = lecturer.is_active
    lecturer.user.is_active = lecturer.is_active
    lecturer.user.save(update_fields=['is_active_account', 'is_active'])
    status = 'activated' if lecturer.is_active else 'deactivated'
    messages.success(request, f'Lecturer {lecturer.staff_id} has been {status}.')
    _log(request, AuditLog.Actions.UPDATE, lecturer, f'{status.capitalize()} lecturer {lecturer.staff_id}.')
    return redirect('lecturers:lecturer_list')
