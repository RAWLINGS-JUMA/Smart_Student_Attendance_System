from django.urls import path
from . import views

app_name = 'lecturers'

urlpatterns = [
    path('', views.LecturerListView.as_view(), name='lecturer_list'),
    path('create/', views.LecturerCreateView.as_view(), name='lecturer_create'),
    path('<int:pk>/', views.lecturer_detail, name='lecturer_detail'),
    path('<int:pk>/edit/', views.LecturerUpdateView.as_view(), name='lecturer_edit'),
    path('<int:pk>/toggle/', views.lecturer_toggle_active, name='lecturer_toggle'),
]
