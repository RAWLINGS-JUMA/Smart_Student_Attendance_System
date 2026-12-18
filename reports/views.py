import csv
from datetime import datetime, timedelta

from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.mixins import role_required
from academics.models import Course, Department, Programme, Semester, AcademicYear, StudentCourse, ClassSession
from students.models import Student
from attendance.models import AttendanceRecord
from attendance.services import AttendanceAnalyzer
from .services import ReportGenerator, pdf_response, excel_response, csv_response


def _get_student_or_none(request):
    if request.user.is_authenticated and request.user.is_student:
        return getattr(request.user, 'student_profile', None)
    return None


def _base_filters(request):
    return {
        'date_from': request.GET.get('date_from', ''),
        'date_to': request.GET.get('date_to', ''),
        'course': request.GET.get('course', ''),
        'department': request.GET.get('department', ''),
        'programme': request.GET.get('programme', ''),
        'semester': request.GET.get('semester', ''),
        'status': request.GET.get('status', ''),
        'q': request.GET.get('q', ''),
        'period': request.GET.get('period', ''),
    }


def _apply_period_filters(f):
    """Apply daily/weekly/monthly preset periods when no explicit dates are supplied."""
    period = (f.get('period') or '').lower()
    today = timezone.localdate()
    if not period:
        return f
    if period == 'daily':
        day = f.get('date_from') or today.isoformat()
        f['date_from'] = day
        f['date_to'] = day
    elif period == 'weekly':
        end = today
        start = today - timedelta(days=6)
        f['date_from'] = f.get('date_from') or start.isoformat()
        f['date_to'] = f.get('date_to') or end.isoformat()
    elif period == 'monthly':
        start = today.replace(day=1)
        f['date_from'] = f.get('date_from') or start.isoformat()
        f['date_to'] = f.get('date_to') or today.isoformat()
    return f


def _apply_record_filters(qs, f):
    if f['date_from']:
        qs = qs.filter(class_session__date__gte=f['date_from'])
    if f['date_to']:
        qs = qs.filter(class_session__date__lte=f['date_to'])
    if f['course']:
        qs = qs.filter(class_session__course_id=f['course'])
    if f['department']:
        qs = qs.filter(student__department_id=f['department'])
    if f['programme']:
        qs = qs.filter(student__programme_id=f['programme'])
    if f['semester']:
        qs = qs.filter(class_session__semester_id=f['semester'])
    if f['status']:
        qs = qs.filter(status=f['status'])
    if f['q']:
        qs = qs.filter(
            Q(student__registration_number__icontains=f['q']) |
            Q(student__user__first_name__icontains=f['q']) |
            Q(student__user__last_name__icontains=f['q']) |
            Q(class_session__course__code__icontains=f['q'])
        )
    return qs


def _report_rows(records):
    rows = []
    for r in records:
        rows.append([
            r.class_session.date.strftime('%Y-%m-%d'),
            r.class_session.course.code,
            r.student.registration_number,
            r.student.full_name,
            r.student.department.code,
            r.get_status_display(),
            r.arrival_time.strftime('%H:%M') if r.arrival_time else '-',
            r.departure_time.strftime('%H:%M') if r.departure_time else '-',
            'Yes' if r.is_submitted else 'No',
        ])
    return rows


REPORT_HEADERS = ['Date', 'Course', 'Reg. No.', 'Student Name', 'Dept', 'Status', 'Arrival', 'Departure', 'Submitted']


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def reports_index(request):
    courses = Course.objects.filter(is_active=True).order_by('code')
    student = _get_student_or_none(request)
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        courses = courses.filter(assignments__lecturer=lecturer).distinct()
    elif student:
        courses = courses.filter(student_registrations__student=student).distinct()
    return render(request, 'reports/index.html', {
        'courses': courses,
        'student_profile': student,
        'page_title': 'Reports & Analytics',
        'page_subtitle': 'Generate attendance reports and export data.',
    })


def _scoped_attendance_queryset(request):
    records = AttendanceRecord.objects.select_related(
        'student__user', 'student__department', 'class_session__course', 'class_session__semester'
    ).filter(is_submitted=True).order_by('-class_session__date', 'student__registration_number')

    student = _get_student_or_none(request)
    if request.user.is_admin:
        return records
    if request.user.is_lecturer:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        return records.filter(class_session__lecturer=lecturer)
    if student:
        return records.filter(student=student)
    return records.none()


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def attendance_report(request):
    f = _apply_period_filters(_base_filters(request))
    records = _scoped_attendance_queryset(request)
    records = _apply_record_filters(records, f)
    records = list(records[:1000])

    total = len(records)
    present = sum(1 for r in records if r.status in ('PRESENT', 'LATE'))
    absent = sum(1 for r in records if r.status == 'ABSENT')
    late = sum(1 for r in records if r.status == 'LATE')
    excused = sum(1 for r in records if r.status == 'EXCUSED')
    rate = round((present / total) * 100, 2) if total else 0

    student = _get_student_or_none(request)
    courses = Course.objects.filter(is_active=True).order_by('code')
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        courses = courses.filter(assignments__lecturer=lecturer).distinct()
    elif student:
        courses = courses.filter(student_registrations__student=student).distinct()

    context = {
        'records': records,
        'filters': f,
        'summary': {'total': total, 'present': present, 'absent': absent, 'late': late, 'excused': excused, 'rate': rate},
        'courses': courses,
        'departments': Department.objects.all() if not student else Department.objects.filter(pk=student.department_id),
        'programmes': Programme.objects.select_related('department') if not student else Programme.objects.filter(pk=student.programme_id),
        'semesters': Semester.objects.select_related('academic_year'),
        'statuses': AttendanceRecord.Status.choices,
        'is_student_view': bool(student),
        'page_title': 'Attendance Report',
        'page_subtitle': 'Filter and review attendance records.' if not student else 'Filter and download your attendance records (daily, weekly, monthly, or custom).',
    }
    return render(request, 'reports/attendance_report.html', context)


def _filtered_records(request):
    f = _apply_period_filters(_base_filters(request))
    records = _scoped_attendance_queryset(request)
    return _apply_record_filters(records, f), f


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def export_attendance_pdf(request):
    records, f = _filtered_records(request)
    rows = _report_rows(records[:2000])
    title = 'Attendance Report'
    student = _get_student_or_none(request)
    if student:
        title = f"Attendance Report - {student.registration_number}"
    gen = ReportGenerator(title)
    subtitle = _subtitle_from_filters(f)
    buf = gen.build_pdf(REPORT_HEADERS, rows, subtitle=subtitle)
    return pdf_response(buf, f"attendance_report_{timezone.now().strftime('%Y%m%d_%H%M')}.pdf")


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def export_attendance_excel(request):
    records, f = _filtered_records(request)
    rows = _report_rows(records[:5000])
    title = 'Attendance Report'
    student = _get_student_or_none(request)
    if student:
        title = f"Attendance Report - {student.registration_number}"
    gen = ReportGenerator(title)
    subtitle = _subtitle_from_filters(f)
    buf = gen.build_excel(REPORT_HEADERS, rows, subtitle=subtitle)
    return excel_response(buf, f"attendance_report_{timezone.now().strftime('%Y%m%d_%H%M')}.xlsx")


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def export_attendance_csv(request):
    records, f = _filtered_records(request)
    rows = _report_rows(records[:10000])
    title = 'Attendance Report'
    student = _get_student_or_none(request)
    if student:
        title = f"Attendance Report - {student.registration_number}"
    gen = ReportGenerator(title)
    content = gen.build_csv(REPORT_HEADERS, rows)
    return csv_response(content, f"attendance_report_{timezone.now().strftime('%Y%m%d_%H%M')}.csv")


def _subtitle_from_filters(f):
    parts = []
    period = (f.get('period') or '').lower()
    if period:
        parts.append(f"Period: {period.capitalize()}")
    if f.get('date_from'):
        parts.append(f"From: {f['date_from']}")
    if f.get('date_to'):
        parts.append(f"To: {f['date_to']}")
    if f.get('status'):
        parts.append(f"Status: {f['status']}")
    return ' | '.join(parts) if parts else 'All submitted attendance records'


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def student_report(request, student_id):
    student = get_object_or_404(Student.objects.select_related('user', 'department', 'programme'), pk=student_id)
    own_student = _get_student_or_none(request)
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        if not StudentCourse.objects.filter(student=student, course__assignments__lecturer=lecturer).exists():
            messages.error(request, 'You do not have permission to view this report.')
            return redirect('reports:index')
    elif own_student and own_student.id != student.id:
        messages.error(request, 'You can only view your own attendance report.')
        return redirect('reports:student_report', student_id=own_student.id)

    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    records = AttendanceRecord.objects.filter(student=student, is_submitted=True).select_related(
        'class_session__course'
    ).order_by('-class_session__date')
    return render(request, 'reports/student_report.html', {
        'student': student, 'overall': overall, 'records': records[:500],
        'is_student_view': bool(own_student),
        'page_title': f'Student Report: {student.registration_number}',
        'page_subtitle': student.full_name,
    })


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def export_student_pdf(request, student_id):
    student = get_object_or_404(Student.objects.select_related('user', 'department', 'programme'), pk=student_id)
    own_student = _get_student_or_none(request)
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        if not StudentCourse.objects.filter(student=student, course__assignments__lecturer=lecturer).exists():
            messages.error(request, 'You do not have permission to export this report.')
            return redirect('reports:index')
    elif own_student and own_student.id != student.id:
        messages.error(request, 'You can only export your own attendance report.')
        return redirect('reports:student_report', student_id=own_student.id)

    analyzer = AttendanceAnalyzer()
    overall = analyzer.student_overall_stats(student)
    headers = ['Course', 'Total Sessions', 'Attended', 'Absent', 'Late', 'Excused', 'Attendance %', 'Status']
    rows = []
    for c in overall['courses']:
        rows.append([c['course'].code, c['total_sessions'], c['attended'], c['absent'], c['late'], c['excused'],
                     f"{c['percentage']}%", c['classification']])
    rows.append(['OVERALL', overall['total_sessions'], overall['attended'], overall['absent'], overall['late'],
                 overall['excused'], f"{overall['percentage']}%", overall['classification']])
    gen = ReportGenerator(f"Student Attendance Report - {student.registration_number}")
    subtitle = f"{student.full_name} | {student.department.name} | {student.programme.name}"
    buf = gen.build_pdf(headers, rows, subtitle=subtitle, landscape_mode=False)
    return pdf_response(buf, f"student_report_{student.registration_number}_{timezone.now().strftime('%Y%m%d')}.pdf")


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def course_report(request, course_id):
    course = get_object_or_404(Course.objects.select_related('department'), pk=course_id)
    student = _get_student_or_none(request)
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        if not course.assignments.filter(lecturer=lecturer).exists():
            messages.error(request, 'You do not have permission to view this report.')
            return redirect('reports:index')
    elif student:
        if not StudentCourse.objects.filter(student=student, course=course).exists():
            messages.error(request, 'You are not registered for this course.')
            return redirect('reports:index')

    semester_id = request.GET.get('semester', '')
    semester = Semester.objects.filter(pk=semester_id).first() if semester_id else None
    analyzer = AttendanceAnalyzer()

    if student:
        # Students only see their own course attendance (privacy)
        stats = analyzer.student_course_stats(student, course, semester=semester)
        stats = {'course': course, 'students': [stats] if stats['total_sessions'] >= 0 else [], 'average_percentage': stats['percentage'], 'total_students': 1}
        sessions = ClassSession.objects.filter(course=course).order_by('-date')
        if semester:
            sessions = sessions.filter(semester=semester)
        return render(request, 'reports/course_report.html', {
            'course': course, 'stats': stats, 'sessions': sessions[:100],
            'semesters': Semester.objects.select_related('academic_year'),
            'semester_filter': semester_id,
            'is_student_view': True,
            'student_profile': student,
            'page_title': f'My Course Report: {course.code}',
            'page_subtitle': course.title,
        })

    stats = analyzer.course_stats(course, semester=semester)
    sessions = ClassSession.objects.filter(course=course).order_by('-date')
    if semester:
        sessions = sessions.filter(semester=semester)
    return render(request, 'reports/course_report.html', {
        'course': course, 'stats': stats, 'sessions': sessions[:100],
        'semesters': Semester.objects.select_related('academic_year'),
        'semester_filter': semester_id,
        'is_student_view': False,
        'page_title': f'Course Report: {course.code}',
        'page_subtitle': course.title,
    })


@role_required('ADMIN', 'LECTURER', 'STUDENT')
def export_course_pdf(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    student = _get_student_or_none(request)
    if request.user.is_lecturer and not request.user.is_admin:
        from lecturers.models import Lecturer
        lecturer = get_object_or_404(Lecturer, user=request.user)
        if not course.assignments.filter(lecturer=lecturer).exists():
            messages.error(request, 'You do not have permission to export this report.')
            return redirect('reports:index')
    elif student:
        if not StudentCourse.objects.filter(student=student, course=course).exists():
            messages.error(request, 'You are not registered for this course.')
            return redirect('reports:index')

    semester_id = request.GET.get('semester', '')
    semester = Semester.objects.filter(pk=semester_id).first() if semester_id else None
    analyzer = AttendanceAnalyzer()

    if student:
        stat = analyzer.student_course_stats(student, course, semester=semester)
        headers = ['Course', 'Total Sessions', 'Attended', 'Absent', 'Late', 'Excused', 'Attendance %', 'Status']
        rows = [[course.code, stat['total_sessions'], stat['attended'], stat['absent'], stat['late'], stat['excused'],
                 f"{stat['percentage']}%", stat['classification']]]
        gen = ReportGenerator(f"Course Attendance Report - {course.code}")
        subtitle = f"{student.full_name} ({student.registration_number}) | {course.title}" + (f" | {semester}" if semester else '')
        buf = gen.build_pdf(headers, rows, subtitle=subtitle, landscape_mode=False)
        return pdf_response(buf, f"course_report_{course.code}_{student.registration_number}_{timezone.now().strftime('%Y%m%d')}.pdf")

    stats = analyzer.course_stats(course, semester=semester)
    headers = ['Reg. No.', 'Student Name', 'Sessions', 'Attended', 'Absent', 'Late', 'Excused', 'Attendance %', 'Status']
    rows = []
    for r in stats['students']:
        rows.append([r['student'].registration_number, r['student'].full_name, r['total_sessions'], r['attended'],
                     r['absent'], r['late'], r['excused'], f"{r['percentage']}%", r['classification']])
    gen = ReportGenerator(f"Course Attendance Report - {course.code}")
    subtitle = f"{course.title}" + (f" | {semester}" if semester else '')
    buf = gen.build_pdf(headers, rows, subtitle=subtitle)
    return pdf_response(buf, f"course_report_{course.code}_{timezone.now().strftime('%Y%m%d')}.pdf")
