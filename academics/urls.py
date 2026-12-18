from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    # Departments
    path('departments/', views.DepartmentListView.as_view(), name='department_list'),
    path('departments/create/', views.DepartmentCreateView.as_view(), name='department_create'),
    path('departments/<int:pk>/edit/', views.DepartmentUpdateView.as_view(), name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # Programmes
    path('programmes/', views.ProgrammeListView.as_view(), name='programme_list'),
    path('programmes/create/', views.ProgrammeCreateView.as_view(), name='programme_create'),
    path('programmes/<int:pk>/edit/', views.ProgrammeUpdateView.as_view(), name='programme_edit'),
    path('programmes/<int:pk>/delete/', views.programme_delete, name='programme_delete'),

    # Academic Years
    path('academic-years/', views.AcademicYearListView.as_view(), name='academic_year_list'),
    path('academic-years/create/', views.AcademicYearCreateView.as_view(), name='academic_year_create'),
    path('academic-years/<int:pk>/edit/', views.AcademicYearUpdateView.as_view(), name='academic_year_edit'),

    # Semesters
    path('semesters/', views.SemesterListView.as_view(), name='semester_list'),
    path('semesters/create/', views.SemesterCreateView.as_view(), name='semester_create'),
    path('semesters/<int:pk>/edit/', views.SemesterUpdateView.as_view(), name='semester_edit'),

    # Courses
    path('courses/', views.CourseListView.as_view(), name='course_list'),
    path('courses/create/', views.CourseCreateView.as_view(), name='course_create'),
    path('courses/<int:pk>/edit/', views.CourseUpdateView.as_view(), name='course_edit'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),

    # Course assignments
    path('course-assignments/', views.CourseAssignmentListView.as_view(), name='assignment_list'),
    path('course-assignments/create/', views.CourseAssignmentCreateView.as_view(), name='assignment_create'),
    path('course-assignments/<int:pk>/delete/', views.assignment_delete, name='assignment_delete'),

    # Student course registrations
    path('course-registrations/', views.StudentCourseListView.as_view(), name='student_course_list'),
    path('course-registrations/create/', views.StudentCourseCreateView.as_view(), name='student_course_create'),
    path('course-registrations/<int:pk>/delete/', views.student_course_delete, name='student_course_delete'),

    # Class sessions
    path('sessions/', views.ClassSessionListView.as_view(), name='session_list'),
    path('sessions/create/', views.ClassSessionCreateView.as_view(), name='session_create'),
    path('sessions/<int:pk>/edit/', views.ClassSessionUpdateView.as_view(), name='session_edit'),
    path('sessions/<int:pk>/cancel/', views.session_cancel, name='session_cancel'),

    # Lecturer-facing
    path('my-courses/', views.my_courses, name='my_courses'),
    path('my-timetable/', views.my_timetable, name='my_timetable'),
]
