"""SQLite database setup for Adeeb Management System."""
from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "adeeb_management.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with foreign-key checks enabled."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the initial tables and safe indexes if they do not exist."""
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin', 'staff')),
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS guardians (
        guardian_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        phone TEXT,
        relationship TEXT,
        notes TEXT
    );

    CREATE TABLE IF NOT EXISTS students (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        admission_no TEXT NOT NULL UNIQUE,
        first_name TEXT NOT NULL,
        last_name TEXT,
        father_name TEXT NOT NULL,
        gender TEXT,
        date_of_birth TEXT,
        photo_path TEXT,
        guardian_id INTEGER,
        address TEXT,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (guardian_id) REFERENCES guardians(guardian_id)
            ON UPDATE CASCADE ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS teachers (
        teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        photo_path TEXT,
        hire_date TEXT,
        is_active INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS courses (
        course_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_name TEXT NOT NULL UNIQUE,
        description TEXT,
        monthly_fee REAL NOT NULL DEFAULT 0 CHECK (monthly_fee >= 0),
        is_active INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS enrollments (
        enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        teacher_id INTEGER,
        start_date TEXT NOT NULL,
        end_date TEXT,
        status TEXT NOT NULL DEFAULT 'active'
            CHECK (status IN ('active', 'completed', 'withdrawn')),
        FOREIGN KEY (student_id) REFERENCES students(student_id),
        FOREIGN KEY (course_id) REFERENCES courses(course_id),
        FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
        UNIQUE (student_id, course_id, start_date)
    );

    CREATE TABLE IF NOT EXISTS attendance (
        attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        enrollment_id INTEGER NOT NULL,
        attendance_date TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('present', 'absent', 'late', 'excused')),
        notes TEXT,
        FOREIGN KEY (enrollment_id) REFERENCES enrollments(enrollment_id),
        UNIQUE (enrollment_id, attendance_date)
    );

    CREATE TABLE IF NOT EXISTS fee_payments (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        enrollment_id INTEGER NOT NULL,
        amount REAL NOT NULL CHECK (amount > 0),
        payment_date TEXT NOT NULL,
        billing_month TEXT NOT NULL,
        received_by INTEGER,
        note TEXT,
        FOREIGN KEY (enrollment_id) REFERENCES enrollments(enrollment_id),
        FOREIGN KEY (received_by) REFERENCES users(user_id)
    );

    CREATE INDEX IF NOT EXISTS idx_students_name ON students(first_name, last_name);
    CREATE INDEX IF NOT EXISTS idx_guardians_name ON guardians(full_name);
    CREATE INDEX IF NOT EXISTS idx_guardians_phone ON guardians(phone);
    CREATE INDEX IF NOT EXISTS idx_teachers_name ON teachers(full_name);
    CREATE INDEX IF NOT EXISTS idx_teachers_phone ON teachers(phone);
    CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(attendance_date);
    CREATE INDEX IF NOT EXISTS idx_payments_date ON fee_payments(payment_date);
    """
    with get_connection() as connection:
        connection.executescript(schema)
