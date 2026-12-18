from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from attendance.models import AttendanceRecord
from notifications.models import Notification
from facial_recognition import services
from facial_recognition.models import FacialTemplate

from .test_core import BaseSetupMixin


def make_test_image():
    """Return a small valid PNG image with no detectable face."""
    import cv2
    import numpy as np
    image = np.full((120, 120, 3), 255, dtype=np.uint8)
    success, buffer = cv2.imencode('.png', image)
    return buffer.tobytes() if success else b''


class FaceAccessTests(BaseSetupMixin, TestCase):
    def setUp(self):
        self.create_base_data()
        self.face_url = reverse('facial_recognition:my_registration')
        self.verify_url = reverse('facial_recognition:verify_attendance', args=[self.session.id])

    def test_student_can_open_face_registration(self):
        self.client.login(username='stu1', password='Pass@12345')
        response = self.client.get(self.face_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Face Registration')

    def test_lecturer_can_open_face_verification(self):
        self.client.login(username='lec1', password='Pass@12345')
        response = self.client.get(self.verify_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Manual Attendance Alternative')

    def test_admin_can_open_registration_list(self):
        self.client.login(username='admin1', password='Pass@12345')
        response = self.client.get(reverse('facial_recognition:registration_list'))
        self.assertEqual(response.status_code, 200)

    def test_lecturer_can_open_verification_session_list(self):
        self.client.login(username='lec1', password='Pass@12345')
        response = self.client.get(reverse('facial_recognition:verify_select'))
        self.assertEqual(response.status_code, 200)

    def test_other_student_cannot_register_for_another_student(self):
        from accounts.models import User
        from students.models import Student
        u2 = User.objects.create_user(username='stu2', password='Pass@12345', role=User.Roles.STUDENT)
        Student.objects.create(
            user=u2, registration_number='REG-002', department=self.dept,
            programme=self.prog, year_of_study=1,
        )
        self.client.login(username='stu2', password='Pass@12345')
        image = SimpleUploadedFile('face.png', make_test_image(), content_type='image/png')
        self.client.post(self.face_url, {'image': image, 'consent': 'on'})
        self.assertFalse(FacialTemplate.objects.filter(student=self.student).exists())

    def test_manual_fallback_records_attendance(self):
        self.client.login(username='lec1', password='Pass@12345')
        response = self.client.post(self.verify_url, {
            'action': 'manual',
            'student': self.student.id,
            'status': AttendanceRecord.Status.PRESENT,
            'remarks': 'Camera unavailable',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        record = AttendanceRecord.objects.get(class_session=self.session, student=self.student)
        self.assertEqual(record.status, AttendanceRecord.Status.PRESENT)

    def test_no_face_detection_reports_error(self):
        if not services.is_available():
            self.skipTest('opencv-contrib-python is not installed')
        with self.assertRaisesMessage(services.FaceServiceError, 'No face was detected'):
            services.detect_faces(make_test_image())


class FaceUploadFeedbackTests(BaseSetupMixin, TestCase):
    def setUp(self):
        self.create_base_data()
        self.face_url = reverse('facial_recognition:my_registration')

    @patch('facial_recognition.views.services.save_student_photo')
    @patch('facial_recognition.views.services.save_template_image')
    @patch('facial_recognition.views.services.build_encoding', return_value=b'encoding')
    def test_upload_notifies_user_and_admin_and_shows_photo(self, _build, save_image, save_photo):
        def assign_template_image(template, uploaded_file):
            template.image = 'faces/REG-001/face.png'
        save_image.side_effect = assign_template_image

        def assign_profile_photo(student, uploaded_file):
            student.photo = 'students/REG-001/profile.png'
        save_photo.side_effect = assign_profile_photo

        self.client.login(username='stu1', password='Pass@12345')
        image = SimpleUploadedFile('face.png', make_test_image(), content_type='image/png')
        response = self.client.post(self.face_url, {'image': image, 'consent': 'on'}, follow=True)

        self.assertEqual(response.status_code, 200)
        messages = [str(message) for message in response.context['messages']]
        self.assertTrue(any('uploaded successfully' in message for message in messages))

        template = FacialTemplate.objects.get(student=self.student)
        self.assertTrue(template.image.name)
        self.assertTrue(Notification.objects.filter(
            recipient=self.stu_user, title='Face registration successful'
        ).exists())
        self.assertTrue(Notification.objects.filter(
            recipient=self.admin, title='New face registration'
        ).exists())

        profile = self.client.get(reverse('accounts:profile'))
        self.assertContains(profile, template.image.url)

        self.client.logout()
        self.client.login(username='admin1', password='Pass@12345')
        detail = self.client.get(reverse('students:student_detail', args=[self.student.pk]))
        self.assertContains(detail, template.image.url)
        self.assertContains(detail, 'Registered face photo')

    @patch('facial_recognition.views.services.save_student_photo')
    @patch('facial_recognition.views.services.build_encoding',
           side_effect=services.FaceServiceError('No face was detected.'))
    def test_unclear_photo_is_still_saved_to_profile(self, _build, save_photo):
        def assign_profile_photo(student, uploaded_file):
            student.photo = 'students/REG-001/profile.png'
        save_photo.side_effect = assign_profile_photo

        self.client.login(username='stu1', password='Pass@12345')
        image = SimpleUploadedFile('face.png', make_test_image(), content_type='image/png')
        response = self.client.post(self.face_url, {'image': image, 'consent': 'on'}, follow=True)

        self.assertEqual(response.status_code, 200)
        messages = [str(message) for message in response.context['messages']]
        self.assertTrue(any('saved to your profile' in message for message in messages))
        self.assertTrue(Notification.objects.filter(
            recipient=self.stu_user, title='Photo uploaded - face registration pending'
        ).exists())
        self.student.refresh_from_db()
        self.assertTrue(self.student.photo.name)
        profile = self.client.get(reverse('accounts:profile'))
        self.assertContains(profile, self.student.photo.url)
