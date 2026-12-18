from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Notification


@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    return render(request, 'admin_panel/notifications/list.html', {
        'notifications': notifications,
        'page_title': 'Notifications',
        'page_subtitle': 'Your recent notifications and alerts.',
    })


@login_required
def mark_read(request, pk):
    n = get_object_or_404(Notification, pk=pk, recipient=request.user)
    n.mark_read()
    next_url = request.GET.get('next') or n.link or 'notifications:list'
    return redirect(next_url)


@login_required
def mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications:list')
