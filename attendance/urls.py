from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_overview, name='overview'),
    path('select-session/', views.select_session, name='select_session'),
    path('record/<int:session_id>/', views.record_attendance, name='record'),
    path('session/<int:session_id>/', views.session_detail, name='session_detail'),
    path('history/', views.attendance_history, name='history'),
    path('student/<int:student_id>/', views.student_attendance_detail, name='student_detail'),
    path('correction/<int:record_id>/', views.correct_attendance, name='correct'),
]
