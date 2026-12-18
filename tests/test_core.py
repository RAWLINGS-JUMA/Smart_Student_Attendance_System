from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import time, timedelta

from accounts.models import User, SystemSetting
from academics.models import Department, Programme, AcademicYear, Semester, Course, CourseAssignment, StudentCourse, ClassSession
from students.models import Student
from lecturers.models import Lecturer
from attendance.models import AttendanceRecord
from attendance.services import AttendanceAnalyzer


class BaseSetupMixin:
    def create_base_data(self):
        self.dept = Department.objects.create(name='Computer Science', code='CS')
        self.prog = Programme.objects.create(name='BSc Computer Science', code='BSC-CS', department=self.dept)
        self.ay = AcademicYear.objects.create(name='2025/2026', start_date='2025-09-01', end_date='2026-08-31', is_current=True)
        self.sem = Semester.objects.create(academic_year=self.ay, name=Semester.Names.SEM2, start_date='2026-01-10', end_date='2026-04-30', is_current=True)
        self.course = Course.objects.create(code='CSC201', title='Data Structures', department=self.dept)

        self.admin = User.objects.create_user(username='admin1', password='Pass@12345', role=User.Roles.ADMIN, is_staff=True)
        self.lec_user = User.objects.create_user(username='lec1', password='Pass@12345', role=User.Roles.LECTURER, first_name='John', last_name='Doe')
        self.lecturer = Lecturer.objects.create(user=self.lec_user, staff_id='LEC-001', department=self.dept)

        self.stu_user = User.objects.create_user(username='stu1', password='Pass@12345', role=User.Roles.STUDENT, first_name='Alice', last_name='Kimani')
        self.student = Student.objects.create(user=self.stu_user, registration_number='REG-001', department=self.dept, programme=self.prog, year_of_study=2)

        CourseAssignment.objects.create(lecturer=self.lecturer, course=self.course, semester=self.sem, academic_year=self.ay)
        StudentCourse.objects.create(student=self.student, course=self.course, semester=self.sem, academic_year=self.ay)

        self.session = ClassSession.objects.create(
            course=self.course, lecturer=self.lecturer, semester=self.sem, academic_year=self.ay,
            venue='Lab 101', date=timezone.localdate() - timedelta(days=1),
            start_time=time(9, 0), end_time=time(11, 0), status=ClassSession.Status.COMPLETED
        )


class AttendanceAnalyzerTests(BaseSetupMixin, TestCase):
    def setUp(self):
        self.create_base_data()

    def test_attendance_percentage_present_and_late_count_as_attended(self):
        AttendanceRecord.objects.create(class_session=self.session, student=self.student, status=AttendanceRecord.Status.PRESENT, is_submitted=True)
        analyzer = AttendanceAnalyzer()
        stats = analyzer.student_course_stats(self.student, self.course, self.sem, self.ay)
        self.assertEqual(stats['total_sessions'], 1)
        self.assertEqual(stats['attended'], 1)
        self.assertEqual(stats['percentage'], 100.0)

        # second session with late
        session2 = ClassSession.objects.create(
            course=self.course, lecturer=self.lecturer, semester=self.sem, academic_year=self.ay,
            venue='Lab 101', date=timezone.localdate() - timedelta(days=2),
            start_time=time(9, 0), end_time=time(11, 0), status=ClassSession.Status.COMPLETED
        )
        AttendanceRecord.objects.create(class_session=session2, student=self.student, status=AttendanceRecord.Status.LATE, is_submitted=True)
        stats = analyzer.student_course_stats(self.student, self.course, self.sem, self.ay)
        self.assertEqual(stats['total_sessions'], 2)
        self.assertEqual(stats['attended'], 2)
        self.assertEqual(stats['late'], 1)
        self.assertEqual(stats['percentage'], 100.0)

    def test_absent_and_excused_calculation(self):
        AttendanceRecord.objects.create(class_session=self.session, student=self.student, status=AttendanceRecord.Status.ABSENT, is_submitted=True)
        session2 = ClassSession.objects.create(
            course=self.course, lecturer=self.lecturer, semester=self.sem, academic_year=self.ay,
            venue='Lab 101', date=timezone.localdate() - timedelta(days=2),
            start_time=time(9, 0), end_time=time(11, 0), status=ClassSession.Status.COMPLETED
        )
        AttendanceRecord.objects.create(class_session=session2, student=self.student, status=AttendanceRecord.Status.EXCUSED, is_submitted=True)
        stats = analyzer = AttendanceAnalyzer().student_course_stats(self.student, self.course, self.sem, self.ay)
        self.assertEqual(stats['total_sessions'], 2)
        self.assertEqual(stats['attended'], 0)
        self.assertEqual(stats['absent'], 1)
        self.assertEqual(stats['excused'], 1)
        self.assertEqual(stats['percentage'], 0.0)
        self.assertEqual(stats['absenteeism_percentage'], 50.0)

    def test_cancelled_session_excluded(self):
        self.session.status = ClassSession.Status.CANCELLED
        self.session.save()
        AttendanceRecord.objects.create(class_session=self.session, student=self.student, status=AttendanceRecord.Status.PRESENT, is_submitted=True)
        stats = AttendanceAnalyzer().student_course_stats(self.student, self.course, self.sem, self.ay)
        self.assertEqual(stats['total_sessions'], 0)
        self.assertEqual(stats['percentage'], 0.0)

    def test_threshold_classification(self):
        analyzer = AttendanceAnalyzer()
        self.assertEqual(analyzer.classify(75), 'Satisfactory')
        self.assertEqual(analyzer.classify(74.9), 'Warning')
        self.assertEqual(analyzer.classify(60), 'Warning')
        self.assertEqual(analyzer.classify(59.9), 'Critical')


class AttendanceWorkflowTests(BaseSetupMixin, TestCase):
    def setUp(self):
        self.create_base_data()

    def test_duplicate_attendance_prevented_by_constraint(self):
        AttendanceRecord.objects.create(class_session=self.session, student=self.student, status=AttendanceRecord.Status.PRESENT)
        with self.assertRaises(Exception):
            AttendanceRecord.objects.create(class_session=self.session, student=self.student, status=AttendanceRecord.Status.ABSENT)

    def test_lecturer_can_record_attendance(self):
        self.client.login(username='lec1', password='Pass@12345')
        url = reverse('attendance:record', args=[self.session.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        post_data = {
            f's_{self.student.id}_status': 'PRESENT',
            f's_{self.student.id}_arrival': '09:00',
            f's_{self.student.id}_departure': '11:00',
            f's_{self.student.id}_remarks': 'On time',
            'action': 'submit',
        }
        resp = self.client.post(url, post_data, follow=True)
        self.assertEqual(resp.status_code, 200)
        rec = AttendanceRecord.objects.get(class_session=self.session, student=self.student)
        self.assertEqual(rec.status, 'PRESENT')
        self.assertTrue(rec.is_submitted)

    def test_student_cannot_access_admin_dashboard(self):
        self.client.login(username='stu1', password='Pass@12345')
        resp = self.client.get(reverse('accounts:user_list'))
        self.assertEqual(resp.status_code, 403)

    def test_lecturer_cannot_access_admin_user_management(self):
        self.client.login(username='lec1', password='Pass@12345')
        resp = self.client.get(reverse('accounts:user_list'))
        self.assertEqual(resp.status_code, 403)


class ModelTests(BaseSetupMixin, TestCase):
    def setUp(self):
        self.create_base_data()

    def test_student_id_auto_generated(self):
        self.assertTrue(self.student.student_id.startswith('STU-'))

    def test_unique_registration_number(self):
        from django.db import IntegrityError
        u2 = User.objects.create_user(username='stu2', password='Pass@12345', role=User.Roles.STUDENT)
        with self.assertRaises(IntegrityError):
            Student.objects.create(user=u2, registration_number='REG-001', department=self.dept, programme=self.prog, year_of_study=1)

    def test_course_assignment_unique(self):
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            CourseAssignment.objects.create(lecturer=self.lecturer, course=self.course, semester=self.sem, academic_year=self.ay)


class SystemSettingsTests(TestCase):
    def test_admin_can_set_university_name_shown_on_login_page(self):
        User.objects.create_user(
            username='settings-admin', password='Pass@12345',
            role=User.Roles.ADMIN, is_staff=True,
        )
        self.client.login(username='settings-admin', password='Pass@12345')
        response = self.client.post(reverse('accounts:system_settings'), {
            'university_name': 'University of My Choice',
            'satisfactory_min': 75,
            'warning_min': 60,
        }, follow=True)
        self.assertEqual(response.status_code, 200)

        settings_obj = SystemSetting.get_settings()
        self.assertEqual(settings_obj.university_name, 'University of My Choice')

        self.client.logout()
        login_page = self.client.get(reverse('accounts:login'))
        self.assertContains(login_page, 'University of My Choice')
