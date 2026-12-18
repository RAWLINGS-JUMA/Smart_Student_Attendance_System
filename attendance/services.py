from django.conf import settings
from django.db.models import Count, Q
from django.utils import timezone
from accounts.models import SystemSetting
from attendance.models import AttendanceRecord
from academics.models import ClassSession, StudentCourse


class AttendanceAnalyzer:
    """Computes attendance statistics and classifications. Demonstrates OOP service layer."""

    def __init__(self, satisfactory_min=None, warning_min=None):
        config = SystemSetting.get_settings()
        self.satisfactory_min = satisfactory_min if satisfactory_min is not None else config.satisfactory_min
        self.warning_min = warning_min if warning_min is not None else config.warning_min

    def _eligible_sessions_qs(self, course=None, student=None, semester=None, academic_year=None, upto_date=None):
        qs = ClassSession.objects.filter(status=ClassSession.Status.COMPLETED)
        # Only sessions that have submitted attendance count as "held with records"
        qs = qs.filter(attendance_records__is_submitted=True).distinct()
        if course:
            qs = qs.filter(course=course)
        if semester:
            qs = qs.filter(semester=semester)
        if academic_year:
            qs = qs.filter(academic_year=academic_year)
        if upto_date:
            qs = qs.filter(date__lte=upto_date)
        if student:
            qs = qs.filter(course__student_registrations__student=student)
            if semester:
                qs = qs.filter(course__student_registrations__semester=semester)
            if academic_year:
                qs = qs.filter(course__student_registrations__academic_year=academic_year)
        return qs

    def student_course_stats(self, student, course, semester=None, academic_year=None):
        sessions = self._eligible_sessions_qs(course=course, student=student, semester=semester, academic_year=academic_year)
        total = sessions.count()
        records = AttendanceRecord.objects.filter(
            student=student, class_session__in=sessions, is_submitted=True
        )
        present = records.filter(status__in=[AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE]).count()
        late = records.filter(status=AttendanceRecord.Status.LATE).count()
        absent = records.filter(status=AttendanceRecord.Status.ABSENT).count()
        excused = records.filter(status=AttendanceRecord.Status.EXCUSED).count()
        unexcused_absent = absent  # absent is unexcused; excused tracked separately
        attended = present  # present + late
        percentage = round((attended / total) * 100, 2) if total > 0 else 0.0
        absenteeism = round((unexcused_absent / total) * 100, 2) if total > 0 else 0.0
        return {
            'student': student,
            'course': course,
            'total_sessions': total,
            'attended': attended,
            'present': present - late,
            'late': late,
            'absent': absent,
            'excused': excused,
            'percentage': percentage,
            'absenteeism_percentage': absenteeism,
            'classification': self.classify(percentage),
        }

    def student_overall_stats(self, student, semester=None, academic_year=None):
        regs = StudentCourse.objects.filter(student=student)
        if semester:
            regs = regs.filter(semester=semester)
        if academic_year:
            regs = regs.filter(academic_year=academic_year)
        course_stats = []
        total_sessions = total_attended = total_absent = total_late = total_excused = 0
        for reg in regs.select_related('course'):
            stat = self.student_course_stats(student, reg.course, semester=reg.semester, academic_year=reg.academic_year)
            course_stats.append(stat)
            total_sessions += stat['total_sessions']
            total_attended += stat['attended']
            total_absent += stat['absent']
            total_late += stat['late']
            total_excused += stat['excused']
        percentage = round((total_attended / total_sessions) * 100, 2) if total_sessions > 0 else 0.0
        absenteeism = round((total_absent / total_sessions) * 100, 2) if total_sessions > 0 else 0.0
        return {
            'student': student,
            'total_sessions': total_sessions,
            'attended': total_attended,
            'absent': total_absent,
            'late': total_late,
            'excused': total_excused,
            'percentage': percentage,
            'absenteeism_percentage': absenteeism,
            'classification': self.classify(percentage),
            'courses': course_stats,
        }

    def classify(self, percentage):
        if percentage >= self.satisfactory_min:
            return 'Satisfactory'
        if percentage >= self.warning_min:
            return 'Warning'
        return 'Critical'

    def classification_badge(self, classification):
        return {
            'Satisfactory': 'success',
            'Warning': 'warning',
            'Critical': 'danger',
        }.get(classification, 'secondary')

    def course_stats(self, course, semester=None, academic_year=None):
        regs = StudentCourse.objects.filter(course=course)
        if semester:
            regs = regs.filter(semester=semester)
        if academic_year:
            regs = regs.filter(academic_year=academic_year)
        students = [r.student for r in regs.select_related('student', 'student__user')]
        rows = [self.student_course_stats(s, course, semester, academic_year) for s in students]
        avg = round(sum(r['percentage'] for r in rows) / len(rows), 2) if rows else 0.0
        return {'course': course, 'students': rows, 'average_percentage': avg, 'total_students': len(rows)}

    def poor_attendance_students(self, course=None, semester=None, academic_year=None, threshold=None):
        """Return students below satisfactory threshold."""
        threshold = threshold if threshold is not None else self.satisfactory_min
        regs = StudentCourse.objects.all()
        if course:
            regs = regs.filter(course=course)
        if semester:
            regs = regs.filter(semester=semester)
        if academic_year:
            regs = regs.filter(academic_year=academic_year)
        results = []
        seen = set()
        for reg in regs.select_related('student', 'student__user', 'course'):
            key = (reg.student_id, reg.course_id, reg.semester_id)
            if key in seen:
                continue
            seen.add(key)
            stat = self.student_course_stats(reg.student, reg.course, reg.semester, reg.academic_year)
            if stat['total_sessions'] > 0 and stat['percentage'] < threshold:
                results.append(stat)
        # sort worst first
        results.sort(key=lambda x: x['percentage'])
        return results

    def dashboard_summary(self):
        from students.models import Student
        from lecturers.models import Lecturer
        from academics.models import Course, Department, ClassSession as CS
        total_students = Student.objects.filter(is_active=True).count()
        total_lecturers = Lecturer.objects.filter(is_active=True).count()
        total_courses = Course.objects.filter(is_active=True).count()
        total_departments = Department.objects.count()
        total_sessions = CS.objects.count()
        # overall attendance
        submitted = AttendanceRecord.objects.filter(is_submitted=True)
        total_records = submitted.count()
        attended = submitted.filter(status__in=[AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE]).count()
        overall_percentage = round((attended / total_records) * 100, 2) if total_records > 0 else 0.0
        poor = self.poor_attendance_students()
        return {
            'total_students': total_students,
            'total_lecturers': total_lecturers,
            'total_courses': total_courses,
            'total_departments': total_departments,
            'total_sessions': total_sessions,
            'overall_percentage': overall_percentage,
            'poor_attendance_count': len(poor),
        }
