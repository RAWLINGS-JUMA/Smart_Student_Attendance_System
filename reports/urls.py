from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_index, name='index'),
    path('attendance/', views.attendance_report, name='attendance_report'),
    path('attendance/export/pdf/', views.export_attendance_pdf, name='export_attendance_pdf'),
    path('attendance/export/excel/', views.export_attendance_excel, name='export_attendance_excel'),
    path('attendance/export/csv/', views.export_attendance_csv, name='export_attendance_csv'),
    path('student/<int:student_id>/', views.student_report, name='student_report'),
    path('student/<int:student_id>/export/pdf/', views.export_student_pdf, name='export_student_pdf'),
    path('course/<int:course_id>/', views.course_report, name='course_report'),
    path('course/<int:course_id>/export/pdf/', views.export_course_pdf, name='export_course_pdf'),
]
