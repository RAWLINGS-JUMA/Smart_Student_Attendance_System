from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import time, timedelta

from accounts.models import User, SystemSetting
from academics.models import Department, Programme, AcademicYear, Semester, Course, CourseAssignment, StudentCourse, ClassSession
from students.models import Student
from lecturers.models import Lecturer
from attendance.models import AttendanceRecord


class Command(BaseCommand):
    help = 'Seed the database with demo data for the Smart Student Attendance System.'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write(self.style.WARNING('Demo data appears to already exist (admin user found). Skipping.'))
            return

        self.stdout.write('Seeding demo data...')

        SystemSetting.get_settings()

        User.objects.create_superuser(
            username='admin', email='admin@university.ac.ke',
            password='Admin@12345', first_name='System', last_name='Administrator',
            role=User.Roles.ADMIN
        )

        cs_dept = Department.objects.create(name='Computer Science', code='CS', description='Department of Computer Science')
        bus_dept = Department.objects.create(name='Business Studies', code='BUS', description='Department of Business Studies')

        bsc_cs = Programme.objects.create(name='BSc Computer Science', code='BSC-CS', department=cs_dept)
        bsc_it = Programme.objects.create(name='BSc Information Technology', code='BSC-IT', department=cs_dept)
        Programme.objects.create(name='Bachelor of Commerce', code='BCOM', department=bus_dept)

        ay = AcademicYear.objects.create(name='2025/2026', start_date='2025-09-01', end_date='2026-08-31', is_current=True)
        Semester.objects.create(academic_year=ay, name=Semester.Names.SEM1, start_date='2025-09-01', end_date='2025-12-31', is_current=False)
        sem2 = Semester.objects.create(academic_year=ay, name=Semester.Names.SEM2, start_date='2026-01-10', end_date='2026-04-30', is_current=True)

        lec_user1 = User.objects.create_user(username='lecturer1', password='Lecturer@123', first_name='James', last_name='Mwangi',
                                             email='j.mwangi@university.ac.ke', role=User.Roles.LECTURER)
        lec1 = Lecturer.objects.create(user=lec_user1, staff_id='LEC-001', department=cs_dept, phone_number='0712000001', office_location='Block A, Room 12')

        lec_user2 = User.objects.create_user(username='lecturer2', password='Lecturer@123', first_name='Grace', last_name='Wanjiku',
                                             email='g.wanjiku@university.ac.ke', role=User.Roles.LECTURER)
        lec2 = Lecturer.objects.create(user=lec_user2, staff_id='LEC-002', department=cs_dept, phone_number='0712000002', office_location='Block B, Room 3')

        c1 = Course.objects.create(code='CSC201', title='Data Structures and Algorithms', department=cs_dept, credit_hours=3)
        c2 = Course.objects.create(code='CSC202', title='Database Systems', department=cs_dept, credit_hours=3)
        c3 = Course.objects.create(code='CSC203', title='Web Application Development', department=cs_dept, credit_hours=3)

        CourseAssignment.objects.create(lecturer=lec1, course=c1, semester=sem2, academic_year=ay)
        CourseAssignment.objects.create(lecturer=lec1, course=c2, semester=sem2, academic_year=ay)
        CourseAssignment.objects.create(lecturer=lec2, course=c3, semester=sem2, academic_year=ay)

        students_data = [
            ('student1', 'Alice', 'Kimani', 'alice.kimani@student.ac.ke', 'REG-2025-001', bsc_cs, 2),
            ('student2', 'Brian', 'Otieno', 'brian.otieno@student.ac.ke', 'REG-2025-002', bsc_cs, 2),
            ('student3', 'Carol', 'Achieng', 'carol.achieng@student.ac.ke', 'REG-2025-003', bsc_it, 2),
            ('student4', 'David', 'Mutua', 'david.mutua@student.ac.ke', 'REG-2025-004', bsc_it, 1),
            ('student5', 'Esther', 'Njeri', 'esther.njeri@student.ac.ke', 'REG-2025-005', bsc_cs, 3),
        ]
        students = []
        for uname, fn, ln, email, reg, prog, yr in students_data:
            u = User.objects.create_user(username=uname, password='Student@123', first_name=fn, last_name=ln,
                                         email=email, role=User.Roles.STUDENT)
            s = Student.objects.create(user=u, registration_number=reg, department=cs_dept, programme=prog,
                                       year_of_study=yr, phone_number='0700000000')
            students.append(s)

        for s in students:
            for c in [c1, c2, c3]:
                StudentCourse.objects.create(student=s, course=c, semester=sem2, academic_year=ay)

        today = timezone.localdate()
        sessions = []
        for day_offset in [14, 10, 7, 3]:
            d = today - timedelta(days=day_offset)
            sessions.append(ClassSession.objects.create(
                course=c1, lecturer=lec1, semester=sem2, academic_year=ay,
                venue='Lab 101', date=d, start_time=time(9, 0), end_time=time(11, 0),
                status=ClassSession.Status.COMPLETED
            ))
        for day_offset in [12, 5]:
            d = today - timedelta(days=day_offset)
            sessions.append(ClassSession.objects.create(
                course=c2, lecturer=lec1, semester=sem2, academic_year=ay,
                venue='Room B2', date=d, start_time=time(11, 30), end_time=time(13, 30),
                status=ClassSession.Status.COMPLETED
            ))
        ClassSession.objects.create(
            course=c1, lecturer=lec1, semester=sem2, academic_year=ay,
            venue='Lab 101', date=today + timedelta(days=2), start_time=time(9, 0), end_time=time(11, 0),
            status=ClassSession.Status.SCHEDULED
        )
        ClassSession.objects.create(
            course=c3, lecturer=lec2, semester=sem2, academic_year=ay,
            venue='Lab 203', date=today + timedelta(days=1), start_time=time(14, 0), end_time=time(16, 0),
            status=ClassSession.Status.SCHEDULED
        )

        statuses_cycle = [
            [AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.PRESENT],
            [AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.PRESENT],
            [AttendanceRecord.Status.LATE, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.EXCUSED, AttendanceRecord.Status.ABSENT],
            [AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.PRESENT],
            [AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT],
            [AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.ABSENT, AttendanceRecord.Status.LATE],
        ]
        for idx, sess in enumerate(sessions):
            pattern = statuses_cycle[idx % len(statuses_cycle)]
            for s_i, student in enumerate(students):
                status = pattern[s_i % len(pattern)]
                AttendanceRecord.objects.create(
                    class_session=sess,
                    student=student,
                    status=status,
                    arrival_time=time(9, 0) if status == AttendanceRecord.Status.PRESENT else (time(9, 20) if status == AttendanceRecord.Status.LATE else None),
                    recorded_by=sess.lecturer.user,
                    is_submitted=True,
                    submitted_at=timezone.now(),
                )

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
        self.stdout.write('Admin login:    admin / Admin@12345')
        self.stdout.write('Lecturer login: lecturer1 / Lecturer@123')
        self.stdout.write('Student login:  student1 / Student@123')
