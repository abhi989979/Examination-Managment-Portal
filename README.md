# Examination Management Portal

The Examination Management Portal is a Flask-based web application for managing the complete examination workflow: course and examination setup, examiner approval and assignment, examination-slot scheduling, student booking, evaluation, and results.

The application provides separate interfaces for **Administrator**, **Examiner**, and **Student** users and uses Flask-Login for authentication and role-based access control.

## Table of Contents

- [Key Features](#key-features)
- [User Roles](#user-roles)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Database Models](#database-models)
- [Application Routes](#application-routes)
- [Local Setup](#local-setup)
- [Running the Application](#running-the-application)
- [Default Administrator Account](#default-administrator-account)
- [Typical Workflows](#typical-workflows)
- [Configuration and Data](#configuration-and-data)
- [Security Notes](#security-notes)
- [Troubleshooting](#troubleshooting)

## Key Features

- Role-based dashboards for administrators, examiners, and students.
- Secure password hashing and Flask-Login session management.
- Admin control of course, examination, rubric, examiner, student, slot, and booking records.
- Examiner approval, activation/deactivation, editing, and assignment workflows.
- Examination slot creation and management.
- Student slot search, booking, and cancellation.
- Student evaluation, marks, and feedback.
- System settings for examiner slot creation and student slot booking.
- Booking rescheduling and examiner reassignment.
- Flash-message notifications and Bootstrap-based templates.

## User Roles

### Administrator

- Create, view, edit, and delete courses.
- Create, view, edit, publish/manage, and delete examinations.
- Create and manage examination rubrics.
- Add examiners and approve, reject, activate, or deactivate examiner accounts.
- Assign approved examiners to examinations.
- Manage system settings.
- View students and update student account status.
- View all examination slots and bookings.
- Reschedule bookings.
- Change the examiner assigned to slots.
- Log out of the application.

### Examiner

- Register and wait for administrator approval.
- View assigned examinations.
- Create examination slots for assigned published examinations.
- View, edit, and delete own slots.
- View students who have booked slots.
- Evaluate students using rubrics.
- Submit marks and feedback.
- Log out of the application.

### Student

- Register and log in.
- View available examination slots.
- Book and cancel slots according to application deadlines and settings.
- View personal booking history.
- View completed examinations and evaluation results or feedback.
- Update profile details.
- Log out of the application.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python |
| Web framework | Flask |
| Authentication | Flask-Login |
| ORM/database layer | Flask-SQLAlchemy / SQLAlchemy |
| Database | SQLite |
| Password security | Werkzeug password hashing |
| Frontend | HTML, Jinja templates, Bootstrap 5 |

Dependencies are listed in `requirements.txt`:

- Flask
- Flask-Login
- Flask-SQLAlchemy
- SQLAlchemy
- Werkzeug

## Project Structure

```text
Examination managment portal/
├── app.py                         # Application setup, routes, and request workflows
├── model.py                       # SQLAlchemy database models
├── requirements.txt               # Python dependencies
├── README.md
├── instance/
│   └── emp.db                     # SQLite database
└── templates/
    ├── base.html
    ├── Login.html
    ├── register.html
    ├── welcome.html
    ├── admin/                     # Administrator pages
    ├── examiner/                  # Examiner pages
    └── student/                   # Student pages
```

## Database Models

The SQLAlchemy models in `model.py` include:

- `User` - accounts, names, emails, password hashes, roles, and account status.
- `Course` - course codes, names, descriptions, status, and creator.
- `ExaminerProfile` - examiner details and approval status.
- `Examination` - title, course, dates, times, duration, location, maximum marks, status, and deadlines.
- `ExaminationRubric` - rubric criteria associated with examinations.
- `ExaminerAssignment` - examiner assignments to examinations.
- `ExaminationSlot` - examiner-created date/time slots and capacity.
- `Booking` - student bookings for slots.
- `Evaluation` - student marks and feedback.
- `SystemSetting` - global examiner slot creation and student booking settings.

SQLite database tables are created with `db.create_all()` when the application context initializes.

## Application Routes

The main route groups are:

| Area | Route examples |
|---|---|
| Public | `/`, `/login`, `/register`, `/logout` |
| Admin dashboard | `/admin_dashboard`, `/admin_settings` |
| Courses | `/add_courses`, `/view_course`, `/edit_course/<course_id>`, `/delete_course/<course_id>` |
| Examinations | `/add_examination`, `/view_examinations`, `/edit_examination/<examination_id>`, `/delete_examination/<examination_id>` |
| Rubrics | `/add_rubric`, `/view_rubrics`, `/edit_rubric/<rubric_id>`, `/delete_rubric/<rubric_id>` |
| Examiner administration | `/add_examiner`, `/view_examiners`, `/assign_examiner`, approve/reject/activate/deactivate/edit routes |
| Examiner workspace | `/examiner_dashboard`, `/create_examiner_slot`, `/my_examiner_slots`, `/edit_examiner_slot/<slot_id>`, `/evaluate_student/<booking_id>` |
| Student workspace | `/student_dashboard`, `/available_slots`, `/my_bookings`, `/update_student_profile`, `/book_slot/<slot_id>`, `/cancel_booking/<booking_id>` |
| Admin monitoring | `/view_students`, `/view_all_slots`, `/view_all_bookings`, `/change_slot_examiner/<slot_id>`, `/reschedule_booking/<booking_id>` |

Route names and exact URL parameters may be inspected in `app.py`.

## Local Setup

### Requirements

- Python 3.10 or newer is recommended.
- `pip`
- A virtual environment (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/abhi989979/Examination-Managment-Portal.git
cd Examination-Managment-Portal
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

From the project root:

```bash
python app.py
```

The application runs Flask's development server in debug mode and normally opens at:

```text
http://127.0.0.1:5000
```

On first startup, Flask-SQLAlchemy creates required tables in `instance/emp.db`, creates default system settings if absent, and initializes/updates the default administrator account.

## Default Administrator Account

The application initializes an administrator account with:

- Email: `admin@gmail.com`
- Password: `admin2007`

Change the default password and the initialization credentials before using this project in a shared or production environment.

## Typical Workflows

### Examination setup

1. Administrator logs in.
2. Administrator creates courses and examinations.
3. Administrator creates or updates rubrics.
4. Administrator approves examiner accounts.
5. Administrator assigns examiners to examinations.

### Slot and booking workflow

1. Examiner opens the examiner dashboard.
2. Examiner creates slots for assigned/published examinations when permitted.
3. Student views available slots.
4. Student books an available slot.
5. Examiner views booked students.
6. Examiner submits an evaluation.

### Rescheduling and reassignment

Administrators can view all bookings and slots, reschedule bookings, and change examiners assigned to slots according to the available application workflows.

## Configuration and Data

- The Flask secret key is read from the `SECRET_KEY` environment variable and falls back to `emp-development.secret`.
- The database URI is configured as SQLite at `sqlite:///emp.db`.
- Flask-SQLAlchemy resolves the relative SQLite path under Flask's `instance` directory.
- System settings control examiner slot creation and student slot booking features.
- The included `instance/emp.db` may contain application data and should be handled carefully.

Example Windows PowerShell environment override:

```powershell
$env:SECRET_KEY="replace-with-a-long-random-secret"
python app.py
```

## Security Notes

- Passwords are stored as Werkzeug password hashes, not plain text.
- Role and account-status checks are used in application routes.
- Debug mode is enabled through `app.run(debug=True)` and should not be used on a public or production server.
- The fallback Flask secret key and default administrator credentials should be replaced before deployment.
- A production WSGI server and production-grade database/session configuration should be used for public deployment.
- SQLite is suitable for development and small deployments but may not fit high-concurrency production workloads.

## Troubleshooting

### Virtual environment activation is blocked on Windows

Run PowerShell as the appropriate user and allow script execution for the current process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### Database or template errors

- Run commands from the project root.
- Confirm `instance/emp.db` and the `templates` directory exist.
- Reinstall dependencies with `pip install -r requirements.txt`.
- Check that the Python environment is the one where dependencies were installed.

### Login problems

- Confirm the account exists and has `Approved` account status.
- Examiner accounts must also have an approved examiner profile.
- Reset local database initialization data only when losing test data is acceptable.
