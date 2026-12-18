from functools import wraps
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*roles):
    """Decorator for function-based views requiring a user role."""
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')
            if request.user.is_superuser or request.user.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access this page.')
            raise PermissionDenied
        return _wrapped
    return decorator


class RoleRequiredMixin(LoginRequiredMixin):
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.is_superuser or request.user.role in self.allowed_roles:
            return super().dispatch(request, *args, **kwargs)
        messages.error(request, 'You do not have permission to access this page.')
        raise PermissionDenied


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['ADMIN']


class LecturerRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['LECTURER']


class StudentRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['STUDENT']
