# Smart Student Attendance System

A Python/Django web application for recording, monitoring, analysing, and reporting student attendance in university classes.

## Features

- **Role-based access control**: Administrator, Lecturer, and Student roles with protected dashboards and permissions.
- **Student management**: Registration, unique student ID generation, photo upload, profile updates, search/filter, activation/deactivation.
- **Lecturer management**: Registration, department assignment, course assignment visibility, activation/deactivation.
- **Academic structure management**: Departments, programmes, academic years, semesters, courses, lecturer-course assignments, student course registrations.
- **Class session management**: Scheduling, editing, cancellation, timetable views, conflict detection.
- **Attendance recording**: Interactive session register with Present/Absent/Late/Excused statuses, arrival/departure times, draft save, submission, duplicate prevention, audit trail.
- **Attendance analysis**: Automatic percentage calculations, absenteeism tracking, configurable thresholds (Satisfactory/Warning/Critical), student/course summaries, poor-attendance identification.
- **Notifications**: In-app notifications for warnings, submission confirmations, and attendance corrections.
- **Reports & exports**: Filterable attendance reports with PDF, Excel, and CSV export; student and course report views.
- **Security**: Django authentication/password hashing, CSRF protection, role-based authorization checks, server-side validation, audit logging.
- **Responsive professional UI**: Consistent navy/white/grey design system across admin, lecturer, and student dashboards.

## Technology Stack

- **Backend**: Python 3, Django 5
- **Database**: MySQL (recommended/production) or SQLite (local quick start)
- **Frontend**: Django Templates, HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js
- **Libraries**: Pillow, ReportLab, OpenPyXL, python-dotenv (OpenCV optional for facial recognition extension)

## Project Structure

```text
SMART_STUDENT_ATTENDANCE/
├── manage.py
├── requirements.txt
├── .env.example
├── config/                 # Django project settings/URLs
├── accounts/               # Auth, users, roles, audit logs, dashboards
├── academics/              # Departments, programmes, courses, sessions
├── students/               # Student profiles and student-facing views
├── lecturers/              # Lecturer profiles and admin views
├── attendance/             # Attendance records, workflow, analytics service
├── reports/                # Report views and PDF/Excel/CSV generation
├── notifications/          # In-app notifications
├── facial_recognition/     # Optional biometric extension scaffold
├── templates/              # Role-based templates
├── static/                 # CSS/JS/assets
└── tests/                  # Automated tests
```

## Setup (Windows / XAMPP MySQL)

### 1. Prerequisites

- Python 3.11+ (Python 3.13 works)
- MySQL Server (XAMPP MySQL is fine) or SQLite for local testing
- pip

### 2. Create and activate a virtual environment

```powershell
cd C:\xampp\htdocs\SMART_STUDENT_ATTENDANCE
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

> Note: `mysqlclient` may require MySQL build tools on Windows. If installation is difficult, use SQLite for local development (see `.env` options) or install a compatible MySQL driver/wheel.

### 4. Configure environment

Copy `.env.example` to `.env` and update values:

```powershell
Copy-Item .env.example .env
```

For local quick start (SQLite):

```env
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
```

For MySQL (XAMPP):

```env
DB_ENGINE=django.db.backends.mysql
DB_NAME=smart_attendance_db
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

Create the MySQL database first (phpMyAdmin or MySQL client):

```sql
CREATE DATABASE smart_attendance_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Run migrations

```powershell
python manage.py migrate
```

### 6. Log in as administrator

The local database is prepared with one administrator account:

- Admin: `admin` / `Admin@12345`

After starting the server, log in with these credentials. From the admin sidebar, create your lecturers and students using **Students**, **Lecturers**, or **User Management**.

### 7. Create your own admin (optional)

```powershell
python manage.py createsuperuser
```

Then set the user's role to `ADMIN` in Django admin (`/admin/`) or via shell if needed.

### 8. Run the development server

```powershell
python manage.py runserver
```

Open: http://127.0.0.1:8000/

Log in as the administrator with the credentials above, then create the users you need.

## Core Workflows

### Administrator
1. Log in.
2. Create departments, programmes, academic years, and semesters.
3. Register lecturers and students.
4. Create courses and assign lecturers.
5. Register students to courses.
6. Schedule class sessions.
7. Monitor attendance records, reports, audit logs, and notifications.

### Lecturer
1. Log in.
2. View assigned courses and timetable.
3. Select a class session and record attendance.
4. Save draft or submit attendance.
5. Review history and generate reports.

### Student
1. Log in.
2. View dashboard summary.
3. Review registered courses, attendance history, and analytics.
4. Receive attendance warnings/notifications.

## Attendance Rules (Implemented)

- Attendance statuses: Present, Absent, Late, Excused.
- Present and Late count as attended.
- Excused absences are tracked separately.
- Cancelled sessions are excluded from calculations.
- Only submitted attendance records are included in analytics/reports.
- Duplicate attendance for the same student and session is prevented (DB unique constraint).
- Attendance thresholds are configurable in System Settings (default: Satisfactory >= 75%, Warning >= 60%, Critical < 60%).

## Testing

Run automated tests:

```powershell
python manage.py test
```

## Facial Recognition (Optional Advanced Feature)

The `facial_recognition` app implements image-upload-based face verification. It is optional: the normal manual attendance register remains the default and a permanent fallback.

### What is included

- **Face image registration with consent**: students upload one clear face photo and give explicit, timestamped consent; they can replace/withdraw it at any time.
- **Face detection**: OpenCV detects exactly one face in the uploaded image and rejects invalid/multiple-face images.
- **Face recognition**: OpenCV LBPH (`opencv-contrib-python`) matches the uploaded attendance photo against registered students.
- **Restricted matching**: only students registered for the selected course/session are considered.
- **Attendance recording**: a confident match creates/updates the attendance record as Present/Late (configurable in the verification form).
- **Unsuccessful recognition**: clear “no match / no face detected / low confidence” messages with retry.
- **Manual alternative**: lecturers can mark any student manually from the same page, and the full manual register remains available.

### Dependencies

Install the contrib build of OpenCV (already listed in `requirements.txt`):

```powershell
pip install -r requirements.txt
```

`requirements.txt` pins `opencv-contrib-python>=4.8,<5` and `numpy>=2.1,<2.2` for compatibility with the LBPH face recogniser bindings on Python 3.13.

Then run migrations (if upgrading an existing installation):

```powershell
python manage.py migrate
```

### Usage

- Student: **Face Registration** in the sidebar → upload photo + tick consent.
- Lecturer: **Face Verification** in the sidebar → select session → upload photo → confirm status.
- Administrator: **Face Registrations** in the sidebar → review/delete registrations.
- Manual fallback: **Record Attendance** or the manual form on the verification page.

> This is a basic academic implementation, not production biometric security. Use HTTPS and restrict media access in production.

## Notes

- Set a strong `SECRET_KEY`, disable `DEBUG`, configure `ALLOWED_HOSTS`, and use MySQL/HTTPS for deployment.
- Uploaded student photos are stored in `media/`.
