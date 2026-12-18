from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User, SystemSetting, AuditLog


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Role & Profile', {'fields': ('role', 'phone_number', 'must_change_password', 'is_active_account')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active_account', 'is_staff')
    list_filter = ('role', 'is_active_account', 'is_staff')


@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ('satisfactory_min', 'warning_min', 'updated_at')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'actor', 'action', 'model_name', 'object_id')
    list_filter = ('action', 'model_name')
    search_fields = ('description', 'object_id', 'actor__username')
