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
- **Notifications**: In-app notifications for warnings, submission confirmations, face-photo uploads, and attendance corrections.
- **Reports & exports**: Filterable attendance reports with **Daily / Weekly / Monthly / Date-range** presets, plus Course and Individual Student reports. Export to **PDF, Excel, and CSV**. Students can download reports for **their own records and courses only**.
- **Optional facial recognition**: Consent-based face photo registration, OpenCV face detection and LBPH matching, attendance recording after verification, unsuccessful-recognition feedback, with the manual register kept as a permanent fallback. See [Facial Recognition](#facial-recognition-optional-advanced-feature).
- **Editable university branding**: The university name shown on the login page and footer is configured in **System Settings** by the administrator.
- **Editable UI theme**: Fonts, font sizes (including small/helper text), and colours are centralised in `static/css/theme.css`. See [UI Customisation](#ui-customisation).
- **Security**: Django authentication/password hashing, CSRF protection, role-based authorization checks, server-side validation, audit logging.
- **Responsive professional UI**: Consistent navy/white/grey design system across admin, lecturer, and student dashboards.

## Technology Stack

- **Backend**: Python 3, Django 5
- **Database**: MySQL / XAMPP MariaDB (the project is configured for MySQL; SQLite is not required)
- **Frontend**: Django Templates, HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js
- **Libraries**: Pillow, ReportLab, OpenPyXL, python-dotenv, mysqlclient (OpenCV is optional for facial recognition)
- **Compatibility**: Includes a small settings patch so Django 5 works with XAMPP's MariaDB 10.4 (Django normally requires MariaDB 10.5+).

## Quick Start — Run the System with `run.bat`

After installing dependencies and starting MySQL in XAMPP with the database loaded:

1. Open **PowerShell** in the project folder:

   ```powershell
   cd C:\xampp\htdocs\SMART_STUDENT_ATTENDANCE
   ```

2. Run the batch script:

   ```powershell
   .\run.bat
   ```

   You can also **double-click `run.bat` in File Explorer**. The script automatically:

   - activates the `venv` (or `.venv`) virtual environment,
   - applies any pending database migrations (`manage.py migrate --noinput`),
   - starts the Django development server on `http://127.0.0.1:8000/`.

3. Open **http://127.0.0.1:8000/** in your browser.

4. Log in with `admin` / `Admin@12345`, then create lecturers and students from the admin sidebar.

5. Press `Ctrl + C` in the terminal window to stop the server.

> PowerShell users can run `.\run.ps1` for the same one-command startup.

## Project Structure

```text
SMART_STUDENT_ATTENDANCE/
├── manage.py
├── requirements.txt
├── .env.example              # Environment template (MySQL defaults)
├── smart_attendance_db.sql   # Ready-to-load MySQL dump (UTF-8)
├── run.bat / run.ps1         # One-command start (migrate + runserver)
├── config/                   # Django project settings/URLs
├── accounts/                 # Auth, users, roles, audit logs, dashboards, SystemSetting
├── academics/                # Departments, programmes, courses, sessions
├── students/                 # Student profiles and student-facing views
├── lecturers/                # Lecturer profiles and admin views
├── attendance/               # Attendance records, workflow, analytics service
├── reports/                  # Report views and PDF/Excel/CSV generation
├── notifications/            # In-app notifications
├── facial_recognition/       # Optional face registration/verification module
├── templates/                # Role-based templates
├── static/
│   ├── css/theme.css         # Editable fonts, sizes, colours
│   └── css/app.css           # Theme-based styles
├── tests/                    # Automated tests
└── media/                    # Uploaded student photos / face images
```

## Setup (Windows / XAMPP MySQL)

### 1. Prerequisites

- Python 3.11+ (Python 3.13 works)
- XAMPP (MySQL/MariaDB)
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

> `mysqlclient` is required for the MySQL connection. The MariaDB 10.4 compatibility patch is already included in `config/settings.py`, so no manual patching is needed.

### 4. Start MySQL in XAMPP

- Open **XAMPP Control Panel**
- Start **MySQL** (and **Apache** if you want phpMyAdmin)

### 5. Load the MySQL database (easy option)

A ready-to-load, UTF-8 encoded SQL file is included:

```text
smart_attendance_db.sql
```

It contains all tables and one administrator account. Importing it creates the `smart_attendance_db` database automatically.

**Option A — phpMyAdmin (recommended for screenshots):**

1. Open `http://localhost/phpmyadmin`
2. Click the **Import** tab
3. Choose `smart_attendance_db.sql`
4. Click **Go**

**Option B — MySQL command:**

```powershell
cmd /c '"C:\xampp\mysql\bin\mysql.exe" -u root < smart_attendance_db.sql'
```

### 6. Configure environment

The project is already configured for XAMPP MySQL in `.env`:

```env
SECRET_KEY=django-insecure-dev-key-change-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=django.db.backends.mysql
DB_NAME=smart_attendance_db
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

If `.env` is missing, copy `.env.example` to `.env` and adjust as needed.

### 7. Run migrations (only if you did not import the SQL file)

```powershell
python manage.py migrate
```

If you imported `smart_attendance_db.sql`, migrations are already recorded — running `migrate` again is harmless.

### 8. Run the development server

**Recommended: one-command startup with `run.bat`** (activates the virtual environment, applies migrations, then starts the server):

```powershell
.\run.bat
```

You can also double-click `run.bat` in File Explorer. PowerShell users can use `.\run.ps1` instead.

Alternatively, run it manually:

```powershell
python manage.py runserver
```

Open: **http://127.0.0.1:8000/**

Press `Ctrl + C` in the terminal to stop the server.

### 9. Log in as administrator

The MySQL database is prepared with **one administrator account only**:

- **Username:** `admin`
- **Password:** `Admin@12345`

Log in with these credentials, then create your lecturers and students from the admin sidebar using **Students**, **Lecturers**, or **User Management**. No demo users are included.

### 10. (Optional) Create your own admin

```powershell
python manage.py createsuperuser
```

Then set the user's role to `ADMIN` in Django admin (`/admin/`).

## Core Workflows

### Administrator

1. Log in.
2. Open **System Settings** to set the university name and attendance thresholds.
3. Create departments, programmes, academic years, and semesters.
4. Register lecturers and students.
5. Create courses, assign lecturers, and register students to courses.
6. Schedule class sessions.
7. Monitor attendance records, reports, audit logs, notifications, and face registrations.

### Lecturer

1. Log in.
2. View assigned courses and timetable.
3. Select a class session and record attendance (manually or via face verification).
4. Save draft or submit attendance.
5. Review history and generate/export reports.

### Student

1. Log in.
2. View dashboard summary.
3. Review registered courses, attendance history, and analytics.
4. Download attendance reports (Daily / Weekly / Monthly / Course / individual record) — scoped to your own data.
5. Register a face photo for optional face verification (with consent).
6. Receive attendance warnings/notifications.

## Attendance Rules (Implemented)

- Attendance statuses: Present, Absent, Late, Excused.
- Present and Late count as attended.
- Excused absences are tracked separately.
- Cancelled sessions are excluded from calculations.
- Only submitted attendance records are included in analytics/reports.
- Duplicate attendance for the same student and session is prevented (DB unique constraint).
- Attendance thresholds are configurable in **System Settings** (default: Satisfactory >= 75%, Warning >= 60%, Critical < 60%).

## Reports and Exports

- **Attendance report** with filters: student, course, department, programme, search text, date range, and **Daily / Weekly / Monthly** presets.
- **Course report** and **Individual student report** views with PDF export.
- **Export formats**: PDF, Excel (.xlsx), CSV.
- **Role scoping**:
  - Administrator: all records.
  - Lecturer: assigned courses/sessions.
  - Student: own records and own courses only.

## System Settings / Branding

- Administrator-only **System Settings** page:
  - **University name** — shown on the login page and footer. A helper note (“Change the University Name here”) appears only under this field.
  - Attendance thresholds (Satisfactory / Warning / Critical).
- No separate branding edit is required elsewhere.

## UI Customisation

All theme values live in `static/css/theme.css` under `:root`:

- Colours: `--navy`, `--navy-2`, `--bg`, `--card`, `--text`, `--muted`, `--border`, `--green`, `--amber`, `--red`
- Font family: `--font-family`
- Font sizes: `--base-font-size`, `--page-title-size`, `--card-title-size`, `--sidebar-brand-size`, `--sidebar-link-size`, `--table-font-size`, `--small-text-size`, `--button-font-size`, `--input-font-size`
- Layout: `--sidebar-width`

`static/css/app.css` uses these variables, so changing a value in `theme.css` updates the UI consistently. `--small-text-size` controls helper/caption/muted text globally.

## Facial Recognition (Optional Advanced Feature)

The `facial_recognition` app implements image-upload-based face verification. It is optional: the normal manual attendance register remains the default and a permanent fallback.

### What is included

- **Face image registration with consent**: students upload one clear face photo and give explicit, timestamped consent; they can replace/withdraw it at any time.
- **Photo visibility**: the uploaded image is always saved to the student profile photo, so it is visible on the student profile and to the administrator (student list/detail and Face Registrations).
- **Upload feedback**: an in-app notification and on-screen message confirm a successful upload; failures show a clear message and do not activate a broken registration.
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

## Testing

Run the automated test suite:

```powershell
python manage.py test
```

All 21 tests pass on the MySQL configuration.

## Notes

- Set a strong `SECRET_KEY`, disable `DEBUG`, configure `ALLOWED_HOSTS`, and use HTTPS for deployment.
- Uploaded student photos and face images are stored in `media/` (git-ignored).
- Only MySQL is required to run the app. `db.sqlite3` is not used and is not included.
- The committed `smart_attendance_db.sql` is UTF-8 encoded and can be imported directly via phpMyAdmin or the MySQL command line.
