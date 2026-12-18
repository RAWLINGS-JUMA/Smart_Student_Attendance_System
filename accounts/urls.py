from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import LoginForm, StyledPasswordChangeForm

app_name = 'accounts'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('password/change/', views.CustomPasswordChangeView.as_view(), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='authentication/password_change_done.html'
    ), name='password_change_done'),
    path('password/reset/', auth_views.PasswordResetView.as_view(
        template_name='authentication/password_reset.html',
        email_template_name='authentication/password_reset_email.txt',
        subject_template_name='authentication/password_reset_subject.txt',
        success_url='/password/reset/done/',
    ), name='password_reset'),
    path('password/reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='authentication/password_reset_done.html'
    ), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='authentication/password_reset_confirm.html',
        success_url='/password/reset/complete/',
    ), name='password_reset_confirm'),
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='authentication/password_reset_complete.html'
    ), name='password_reset_complete'),

    # Admin user management
    path('manage/users/', views.UserListView.as_view(), name='user_list'),
    path('manage/users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('manage/users/<int:pk>/edit/', views.UserUpdateView.as_view(), name='user_update'),
    path('manage/users/<int:pk>/toggle/', views.user_toggle_active, name='user_toggle'),
    path('manage/settings/', views.system_settings_view, name='system_settings'),
    path('manage/audit-logs/', views.AuditLogListView.as_view(), name='audit_logs'),
]
