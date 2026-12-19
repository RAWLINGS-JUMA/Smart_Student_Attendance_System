from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.mixins import AdminRequiredMixin, role_required
from accounts.models import AuditLog
from academics.models import ClassSession, StudentCourse
from students.models import Student
from notifications.models import Notification
from .forms import AttendanceRecordForm
from .models import AttendanceRecord
from .services import AttendanceAnalyzer


def _log(request, action, obj, description):
    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action, model_name=obj.__class__.__name__, object_id=str(obj.pk),
        description=description, ip_address=request.META.get('REMOTE_ADDR'),
    )


@role_required('ADMIN', 'LECTURER')
def attendance_overview(request):
    """Admin sees all; lecturer sees own."""
    sessions = ClassSession.objects.select_related('course', 'lecturer__user', 'semester').order_by('-date', '-start_time')
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        sessions = sessions.filter(lecturer=lecturer)
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    if q:
        sessions = sessions.filter(Q(course__code__icontains=q) | Q(course__title__icontains=q) | Q(venue__icontains=q))
    if status:
        sessions = sessions.filter(status=status)
    # annotate submission state
    session_rows = []
    for s in sessions[:100]:
        total = s.attendance_records.count()
        submitted = s.attendance_records.filter(is_submitted=True).count()
        session_rows.append({
            'session': s,
            'total': total,
            'submitted': submitted,
            'is_submitted': total > 0 and total == submitted,
            'pending': total == 0,
        })
    return render(request, 'attendance/overview.html', {
        'session_rows': session_rows,
        'page_title': 'Attendance Records',
        'page_subtitle': 'View and manage attendance by class session.',
        'q': q, 'status_filter': status, 'statuses': ClassSession.Status.choices,
    })


@role_required('LECTURER')
def select_session(request):
    from lecturers.models import Lecturer
    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, 'Your lecturer profile is not set up. Contact the administrator.')
        sessions = ClassSession.objects.none()
    else:
        sessions = ClassSession.objects.filter(lecturer=lecturer).exclude(
            status=ClassSession.Status.CANCELLED
        ).select_related('course', 'semester', 'academic_year').order_by('-date', '-start_time')
    q = request.GET.get('q', '').strip()
    if q:
        sessions = sessions.filter(Q(course__code__icontains=q) | Q(course__title__icontains=q))
    return render(request, 'attendance/select_session.html', {
        'sessions': sessions[:100],
        'page_title': 'Record Attendance',
        'page_subtitle': 'Select a class session to record attendance.',
        'q': q,
    })


@role_required('LECTURER')
def record_attendance(request, session_id):
    from lecturers.models import Lecturer
    lecturer = Lecturer.objects.filter(user=request.user).first()
    if not lecturer:
        messages.error(request, 'Your lecturer profile is not set up. Contact the administrator.')
        return redirect('attendance:select_session')
    session = get_object_or_404(
        ClassSession.objects.select_related('course', 'semester', 'academic_year'),
        pk=session_id, lecturer=lecturer
    )
    if session.status == ClassSession.Status.CANCELLED:
        messages.error(request, 'Attendance cannot be recorded for a cancelled session.')
        return redirect('attendance:select_session')

    # get registered students for this course/semester/year
    regs = StudentCourse.objects.filter(
        course=session.course, semester=session.semester, academic_year=session.academic_year
    ).select_related('student__user', 'student__department').order_by('student__registration_number')
    students = [r.student for r in regs]

    # ensure attendance records exist for each student
    existing = {r.student_id: r for r in AttendanceRecord.objects.filter(class_session=session)}
    rows = []
    for student in students:
        rec = existing.get(student.id)
        if not rec:
            rec = AttendanceRecord(class_session=session, student=student, status=AttendanceRecord.Status.ABSENT)
        rows.append({'student': student, 'record': rec})

    already_submitted = bool(rows) and all(r['record'].pk and r['record'].is_submitted for r in rows)

    if request.method == 'POST':
        action = request.POST.get('action', 'save')
        errors = []
        to_save = []
        for row in rows:
            student = row['student']
            prefix = f"s_{student.id}"
            status = request.POST.get(f"{prefix}_status", AttendanceRecord.Status.ABSENT)
            arrival = request.POST.get(f"{prefix}_arrival", '').strip() or None
            departure = request.POST.get(f"{prefix}_departure", '').strip() or None
            remarks = request.POST.get(f"{prefix}_remarks", '').strip()
            if status not in AttendanceRecord.Status.values:
                errors.append(f"Invalid status for {student.registration_number}.")
                continue
            if status == AttendanceRecord.Status.ABSENT and (arrival or departure):
                # allow but clear? better keep as is; just a soft note
                pass
            if arrival and departure and arrival >= departure:
                errors.append(f"Departure time must be after arrival time for {student.registration_number}.")
            rec = row['record']
            rec.status = status
            rec.arrival_time = arrival
            rec.departure_time = departure
            rec.remarks = remarks
            rec.recorded_by = request.user
            to_save.append(rec)

        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            try:
                with transaction.atomic():
                    for rec in to_save:
                        if action == 'submit':
                            rec.is_submitted = True
                            rec.submitted_at = timezone.now()
                        rec.save()
                    # mark session completed on submit
                    if action == 'submit':
                        session.status = ClassSession.Status.COMPLETED
                        session.save(update_fields=['status'])
                        _log(request, AuditLog.Actions.SUBMIT, session, f'Submitted attendance for {session}.')
                        # notify admin/lecturer
                        Notification.objects.create(
                            recipient=request.user,
                            title='Attendance submitted',
                            message=f'Attendance for {session.course.code} on {session.date} was submitted successfully.',
                            notification_type=Notification.Types.SUBMISSION,
                            link=f'/attendance/session/{session.id}/',
                        )
                        # warnings for poor attendance
                        _generate_attendance_warnings(session, request.user)
                        messages.success(request, 'Attendance submitted successfully.')
                    else:
                        _log(request, AuditLog.Actions.UPDATE, session, f'Saved attendance draft for {session}.')
                        messages.success(request, 'Attendance draft saved. You can review and submit when ready.')
                return redirect('attendance:session_detail', session_id=session.id)
            except Exception as exc:
                messages.error(request, f'Could not save attendance: {exc}')

    # build display rows
    display_rows = []
    for row in rows:
        rec = row['record']
        display_rows.append({
            'student': row['student'],
            'record': rec,
        })

    return render(request, 'attendance/record.html', {
        'session': session,
        'rows': display_rows,
        'already_submitted': already_submitted,
        'status_choices': AttendanceRecord.Status.choices,
        'page_title': 'Record Attendance',
        'page_subtitle': f'{session.course.code} - {session.course.title} ({session.date})',
    })


def _generate_attendance_warnings(session, actor):
    """Create notifications for students with poor attendance in this course."""
    analyzer = AttendanceAnalyzer()
    regs = StudentCourse.objects.filter(course=session.course, semester=session.semester, academic_year=session.academic_year).select_related('student__user')
    for reg in regs:
        stat = analyzer.student_course_stats(reg.student, session.course, session.semester, session.academic_year)
        if stat['total_sessions'] == 0:
            continue
        if stat['classification'] == 'Critical':
            Notification.objects.create(
                recipient=reg.student.user,
                title='Critical attendance warning',
                message=(f'Your attendance for {session.course.code} is {stat["percentage"]}%. '
                         f'This is below the required threshold. Please contact your lecturer or academic advisor.'),
                notification_type=Notification.Types.CRITICAL,
                link='/students/my-attendance/',
            )
        elif stat['classification'] == 'Warning':
            Notification.objects.create(
                recipient=reg.student.user,
                title='Low attendance warning',
                message=(f'Your attendance for {session.course.code} is {stat["percentage"]}%. '
                         f'You are approaching the minimum attendance threshold.'),
                notification_type=Notification.Types.WARNING,
                link='/students/my-attendance/',
            )


@role_required('ADMIN', 'LECTURER')
def session_detail(request, session_id):
    session = get_object_or_404(
        ClassSession.objects.select_related('course', 'lecturer__user', 'semester', 'academic_year'),
        pk=session_id
    )
    # lecturers can only view their own
    if request.user.is_lecturer and not request.user.is_admin:
        if not hasattr(request.user, 'lecturer_profile') or session.lecturer_id != request.user.lecturer_profile.id:
            messages.error(request, 'You do not have permission to view this session.')
            return redirect('attendance:overview')

    records = AttendanceRecord.objects.filter(class_session=session).select_related('student__user').order_by('student__registration_number')
    totals = {
        'total': records.count(),
        'present': records.filter(status=AttendanceRecord.Status.PRESENT).count(),
        'absent': records.filter(status=AttendanceRecord.Status.ABSENT).count(),
        'late': records.filter(status=AttendanceRecord.Status.LATE).count(),
        'excused': records.filter(status=AttendanceRecord.Status.EXCUSED).count(),
    }
    totals['attended'] = totals['present'] + totals['late']
    submitted = records.exists() and not records.filter(is_submitted=False).exists()
    return render(request, 'attendance/session_detail.html', {
        'session': session, 'records': records, 'totals': totals, 'submitted': submitted,
        'page_title': 'Session Attendance Details',
        'page_subtitle': f'{session.course.code} - {session.date}',
    })


@role_required('ADMIN', 'LECTURER')
def attendance_history(request):
    sessions = ClassSession.objects.select_related('course', 'lecturer__user').order_by('-date')
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        sessions = sessions.filter(lecturer=lecturer)
    return render(request, 'attendance/history.html', {
        'sessions': sessions[:200],
        'page_title': 'Attendance History',
        'page_subtitle': 'Review past class sessions and attendance submissions.',
    })


@role_required('ADMIN', 'LECTURER')
def student_attendance_detail(request, student_id):
    student = get_object_or_404(Student.objects.select_related('user', 'department', 'programme'), pk=student_id)
    # lecturer access limit: only students in their courses
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        allowed = StudentCourse.objects.filter(student=student, course__assignments__lecturer=lecturer).exists()
        if not allowed:
            messages.error(request, 'You do not have permission to view this student.')
            return redirect('attendance:overview')
    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    records = AttendanceRecord.objects.filter(student=student, is_submitted=True).select_related('class_session__course').order_by('-class_session__date')
    return render(request, 'attendance/student_detail.html', {
        'student': student, 'overall': overall, 'records': records[:200],
        'page_title': f'Attendance: {student.registration_number}',
        'page_subtitle': student.full_name,
    })


@role_required('ADMIN')
def correct_attendance(request, record_id):
    """Admin correction with audit trail."""
    record = get_object_or_404(AttendanceRecord.objects.select_related('student__user', 'class_session__course'), pk=record_id)
    if request.method == 'POST':
        form = AttendanceRecordForm(request.POST, instance=record)
        if form.is_valid():
            old_status = record.status
            rec = form.save(commit=False)
            rec.recorded_by = request.user
            rec.save()
            _log(request, AuditLog.Actions.CORRECT, rec,
                 f'Corrected attendance for {record.student.registration_number} in {record.class_session}: {old_status} -> {rec.status}.')
            # notify student
            Notification.objects.create(
                recipient=record.student.user,
                title='Attendance record corrected',
                message=f'Your attendance record for {record.class_session.course.code} on {record.class_session.date} was corrected ({old_status} to {rec.status}).',
                notification_type=Notification.Types.CORRECTION,
                link='/students/my-attendance/',
            )
            messages.success(request, 'Attendance record corrected.')
            return redirect('attendance:session_detail', session_id=record.class_session_id)
    else:
        form = AttendanceRecordForm(instance=record)
    return render(request, 'attendance/correct.html', {
        'form': form, 'record': record,
        'page_title': 'Correct Attendance Record',
        'page_subtitle': f'{record.student.registration_number} - {record.class_session}',
    })
