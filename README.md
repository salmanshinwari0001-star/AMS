# Adeeb Management System (AMS)

Offline Windows desktop application for Adeeb Educational Center.

## Technology
- Python 3.10+
- Tkinter desktop GUI
- SQLite database (local/offline)
- PyInstaller for Windows EXE packaging (later stage)

## Run
1. Install Python 3.10 or newer.
2. Open this repository in PyCharm.
3. Run `main.py`.

No Django or web server is used.

## Current foundation
- Application entry point
- SQLite database initialization
- Initial tables for users, students, guardians, teachers, courses, enrollments, attendance, and fee payments
- Basic desktop dashboard

## Important privacy note
Do not commit real student, parent/guardian, teacher, password, or financial records. The repository is public.

## People management (implemented)
The desktop dashboard now opens dedicated management windows for:
- Students: admission number, names, father name, gender, date of birth, guardian link, address, and photo.
- Parents/guardians: name, phone, relationship, and notes.
- Teachers: name, phone, email, hire date, and photo.

Each module supports create, view, edit, delete, and text search. Photo files are copied to the local `data/photos/` folder; only the relative photo path is stored in SQLite. The local database and personal photos are excluded from Git commits.

## Run tests
```bash
python -m unittest discover -s tests
```
