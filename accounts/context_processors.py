from .models import SystemSetting


def system_settings(request):
    """Make editable branding/setting values available in all templates."""
    return {'system_settings': SystemSetting.get_settings()}
