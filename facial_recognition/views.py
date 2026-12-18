from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.mixins import role_required
from accounts.models import AuditLog, User
from academics.models import ClassSession, StudentCourse
from attendance.models import AttendanceRecord
from lecturers.models import Lecturer
from notifications.models import Notification
from students.models import Student

from .forms import FaceRegistrationForm, FaceVerificationForm, ManualVerificationForm
from .models import FacialTemplate
from . import services


def _log(request, action, obj, description):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action,
        model_name=obj.__class__.__name__,
        object_id=str(obj.pk),
        description=description,
        ip_address=request.META.get('REMOTE_ADDR'),
    )


def _notify_admins(title, message, link):
    for admin in User.objects.filter(
        Q(role=User.Roles.ADMIN) | Q(is_superuser=True)
    ).distinct():
        Notification.objects.create(
            recipient=admin,
            title=title,
            message=message,
            notification_type=Notification.Types.INFO,
            link=link,
        )


def _own_student(request):
    student = getattr(request.user, 'student_profile', None)
    if student is None:
        raise PermissionDenied('Only student accounts can register a face template.')
    return student


@role_required('STUDENT')
def my_face_registration(request):
    """Self-service face registration with explicit, timestamped consent."""
    student = _own_student(request)
    template = FacialTemplate.objects.filter(student=student).first()
    if request.method == 'POST':
        if request.POST.get('action') == 'withdraw':
            if template:
                template.withdraw_consent()
                if template.image:
                    template.image.delete(save=False)
                    template.image = None
                    template.encoding = None
                    template.save(update_fields=['image', 'encoding'])
                _log(request, AuditLog.Actions.DELETE, template,
                     f'Face registration withdrawn by {student.registration_number}.')
                messages.success(request, 'Face registration and consent have been withdrawn. Manual attendance remains available.')
            return redirect('facial_recognition:my_registration')

        form = FaceRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_image = form.cleaned_data['image']
            # Always save the uploaded image to the student's profile so it is
            # visible immediately in My Profile and on the admin student page.
            services.save_student_photo(student, uploaded_image)
            student.save(update_fields=['photo', 'updated_at'])
            _notify_admins(
                'Student photo uploaded',
                f'{student.registration_number} uploaded a profile photo.',
                f'/students/{student.pk}/',
            )

            image_bytes = services.uploaded_image_bytes(uploaded_image)
            try:
                encoding = services.build_encoding(image_bytes)
            except services.FaceServiceError as exc:
                Notification.objects.create(
                    recipient=request.user,
                    title='Photo uploaded - face registration pending',
                    message=(f'Your photo was saved to your profile, but face registration was not '
                             f'activated: {exc} Upload a clearer front-facing photo to enable verification.'),
                    notification_type=Notification.Types.INFO,
                    link='/face/my-registration/',
                )
                messages.warning(
                    request,
                    f'Photo uploaded and saved to your profile. Face registration was not activated: {exc} '
                    f'Upload a clearer front-facing photo to enable verification.',
                )
                return redirect('facial_recognition:my_registration')

            if template is None:
                template = FacialTemplate(student=student)
            services.save_template_image(template, uploaded_image)
            template.encoding = encoding
            template.consent_given = True
            template.consent_date = timezone.now()
            template.consent_withdrawn_at = None
            template.is_active = True
            template.save()
            _log(request, AuditLog.Actions.UPDATE, template,
                 f'Face registered with consent for {student.registration_number}.')
            Notification.objects.create(
                recipient=request.user,
                title='Face registration successful',
                message='Your face photo was uploaded successfully and consent was recorded. You can replace or withdraw it at any time.',
                notification_type=Notification.Types.INFO,
                link='/face/my-registration/',
            )
            _notify_admins(
                'New face registration',
                f'{student.registration_number} uploaded a face photo and recorded consent.',
                '/face/registrations/',
            )
            messages.success(request, 'Face photo uploaded successfully. Your consent has been recorded.')
            return redirect('facial_recognition:my_registration')
        else:
            for error in form.errors.values():
                for message in error:
                    messages.error(request, message)
    else:
        form = FaceRegistrationForm()

    return render(request, 'facial_recognition/my_registration.html', {
        'form': form,
        'template': template,
        'is_available': services.is_available(),
        'page_title': 'Face Registration',
        'page_subtitle': 'Optional attendance verification by face image (consent required).',
    })


@role_required('ADMIN')
def registration_list(request):
    templates = FacialTemplate.objects.select_related(
        'student__user', 'student__department'
    ).order_by('student__registration_number')
    return render(request, 'facial_recognition/registration_list.html', {
        'templates': templates,
        'is_available': services.is_available(),
        'page_title': 'Face Registrations',
        'page_subtitle': 'Review consent-based face registrations for students.',
    })


@role_required('ADMIN')
def delete_registration(request, template_id):
    template = get_object_or_404(FacialTemplate.objects.select_related('student'), pk=template_id)
    if request.method == 'POST':
        student_name = template.student.registration_number
        if template.image:
            template.image.delete(save=False)
        template.delete()
        _log(request, AuditLog.Actions.DELETE, template,
             f'Face registration deleted for {student_name} by administrator.')
        messages.success(request, 'Face registration deleted. The student can still use manual attendance.')
    return redirect('facial_recognition:registration_list')


def _lecturer_session(request, session_id):
    lecturer = get_object_or_404(Lecturer, user=request.user)
    return get_object_or_404(
        ClassSession.objects.select_related('course', 'semester', 'academic_year'),
        pk=session_id, lecturer=lecturer
    )


@role_required('LECTURER')
def verify_select(request):
    lecturer = get_object_or_404(Lecturer, user=request.user)
    sessions = ClassSession.objects.filter(lecturer=lecturer).exclude(
        status=ClassSession.Status.CANCELLED
    ).select_related('course', 'semester').order_by('-date', '-start_time')
    q = request.GET.get('q', '').strip()
    if q:
        sessions = sessions.filter(
            Q(course__code__icontains=q) | Q(course__title__icontains=q)
        )
    return render(request, 'facial_recognition/verify_select.html', {
        'sessions': sessions[:100],
        'q': q,
        'is_available': services.is_available(),
        'page_title': 'Face Verification',
        'page_subtitle': 'Select a session to verify attendance by face image.',
    })


@role_required('LECTURER')
def verify_attendance(request, session_id):
    """Upload a face image, match registered students, and record attendance."""
    session = _lecturer_session(request, session_id)
    if session.status == ClassSession.Status.CANCELLED:
        messages.error(request, 'Face verification cannot be used for a cancelled session.')
        return redirect('attendance:select_session')

    students = [
        reg.student for reg in StudentCourse.objects.filter(
            course=session.course,
            semester=session.semester,
            academic_year=session.academic_year,
        ).select_related('student__user', 'student__department').order_by('student__registration_number')
    ]
    students_qs = Student.objects.filter(pk__in=[s.pk for s in students])
    manual_form = ManualVerificationForm(students_qs, data=request.POST or None)
    verification_form = FaceVerificationForm(data=request.POST or None, files=request.FILES or None)
    result = None

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'manual':
            if manual_form.is_valid():
                student = manual_form.cleaned_data['student']
                status = manual_form.cleaned_data['status']
                with transaction.atomic():
                    record, _ = AttendanceRecord.objects.get_or_create(
                        class_session=session, student=student,
                        defaults={'status': AttendanceRecord.Status.ABSENT},
                    )
                    record.status = status
                    record.remarks = manual_form.cleaned_data['remarks']
                    record.recorded_by = request.user
                    record.save()
                    _log(request, AuditLog.Actions.UPDATE, record,
                         f'Manual attendance fallback for {student.registration_number} in {session}: {status}.')
                messages.success(request, f'{student.registration_number} marked {status.lower()} manually.')
                return redirect('attendance:session_detail', session_id=session.id)
            messages.error(request, 'Manual attendance details are incomplete.')

        elif action == 'verify':
            if verification_form.is_valid():
                try:
                    image_bytes = services.uploaded_image_bytes(verification_form.cleaned_data['image'])
                    templates = list(
                        FacialTemplate.objects.filter(student__in=students, is_active=True, consent_given=True)
                        .exclude(encoding=None)
                        .select_related('student__user')
                    )
                    matches = services.match_students(image_bytes, templates)
                    if not matches:
                        result = {
                            'matched': False,
                            'message': 'No confident match found. Retry with a clearer image or use the manual attendance option below.',
                        }
                        messages.warning(request, result['message'])
                    else:
                        match = matches[0]
                        student = match['student']
                        status = verification_form.cleaned_data['status']
                        with transaction.atomic():
                            record, _ = AttendanceRecord.objects.get_or_create(
                                class_session=session, student=student,
                                defaults={'status': AttendanceRecord.Status.ABSENT},
                            )
                            record.status = status
                            record.remarks = 'Verified by face image'
                            record.recorded_by = request.user
                            record.save()
                            _log(request, AuditLog.Actions.UPDATE, record,
                                 f'Face verification attendance for {student.registration_number} in {session}: {status} '
                                 f'(confidence {match["confidence"]}).')
                        result = {
                            'matched': True,
                            'student': student,
                            'confidence': match['confidence'],
                            'status': status,
                        }
                        messages.success(request, f'Verified {student.registration_number} and recorded {status.lower()}.')
                except services.FaceServiceError as exc:
                    result = {'matched': False, 'message': str(exc)}
                    messages.error(request, str(exc))
            else:
                for error in verification_form.errors.values():
                    for message in error:
                        messages.error(request, message)

    registered_count = FacialTemplate.objects.filter(
        student__in=students, is_active=True, consent_given=True
    ).exclude(encoding=None).count()
    return render(request, 'facial_recognition/verify_attendance.html', {
        'session': session,
        'verification_form': verification_form,
        'manual_form': manual_form,
        'result': result,
        'registered_count': registered_count,
        'student_count': len(students),
        'is_available': services.is_available(),
        'page_title': 'Face Verification',
        'page_subtitle': f'{session.course.code} - {session.date.strftime("%d %b %Y")}',
    })
