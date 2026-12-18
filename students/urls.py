from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.StudentListView.as_view(), name='student_list'),
    path('create/', views.StudentCreateView.as_view(), name='student_create'),
    path('<int:pk>/', views.student_detail, name='student_detail'),
    path('<int:pk>/edit/', views.StudentUpdateView.as_view(), name='student_edit'),
    path('<int:pk>/toggle/', views.student_toggle_active, name='student_toggle'),
    path('my-attendance/', views.my_attendance, name='my_attendance'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('my-analytics/', views.my_analytics, name='my_analytics'),
]
