from django.urls import path

from . import views

app_name = 'facial_recognition'

urlpatterns = [
    path('my-registration/', views.my_face_registration, name='my_registration'),
    path('registrations/', views.registration_list, name='registration_list'),
    path('registrations/<int:template_id>/delete/', views.delete_registration, name='delete_registration'),
    path('verify/', views.verify_select, name='verify_select'),
    path('verify/<int:session_id>/', views.verify_attendance, name='verify_attendance'),
]
