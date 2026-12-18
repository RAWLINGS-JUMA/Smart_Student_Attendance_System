def notification_counts(request):
    if request.user.is_authenticated:
        unread = request.user.notifications.filter(is_read=False).count()
        recent = request.user.notifications.order_by('-created_at')[:5]
        return {'unread_notifications_count': unread, 'recent_notifications': recent}
    return {'unread_notifications_count': 0, 'recent_notifications': []}
