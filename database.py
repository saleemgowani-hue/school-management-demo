"""
================================================================================
 database.py  --  Data & Business Logic Layer
 School Management Software (EduManage Pro)
================================================================================
 Owns everything that touches school.db: schema creation, seed data, the
 authentication/role system, the 14-day trial + 25-key license system, and
 all read/write helpers used by app.py.

 app.py (the Streamlit UI) imports this module and never talks to SQLite
 directly. Keeping the two separate means the data layer can be reused,
 unit-tested, or swapped onto another database engine without touching any
 screen.
================================================================================
"""

import base64
import hashlib
import io
import os
import secrets
import sqlite3
import string
from contextlib import closing
from datetime import date, datetime, timedelta

import pandas as pd

LICENSE_KEY_FILE = "license_keys.txt"

# ==============================================================================
# CONSTANTS
# ==============================================================================

DB_PATH = "school.db"
APP_NAME = "EduManage Pro"
TRIAL_DAYS = 14
LICENSE_VALIDITY_DAYS = 365
TOTAL_LICENSE_KEYS = 25

ROLES = ["Super Admin", "Principal", "Accountant", "Teacher", "Reception", "Librarian"]

# Which sidebar modules each role is allowed to open.
ROLE_PERMISSIONS = {
    "Super Admin": "ALL",
    "Principal": [
        "Dashboard", "Students", "Classes", "Attendance", "Fees", "Exams",
        "Teachers", "Staff", "Library", "Transport", "Hostel", "Notice Board",
        "Certificates", "Reports", "Global Search", "Settings",
    ],
    "Accountant": [
        "Dashboard", "Fees", "Reports", "Global Search",
    ],
    "Teacher": [
        "Dashboard", "Students", "Attendance", "Exams", "Notice Board",
        "Global Search",
    ],
    "Reception": [
        "Dashboard", "Students", "Attendance", "Notice Board", "Certificates",
        "Global Search",
    ],
    "Librarian": [
        "Dashboard", "Library", "Global Search",
    ],
}

GRADE_TABLE = [
    (90, 100, "A+"), (80, 89.99, "A"), (70, 79.99, "B+"),
    (60, 69.99, "B"), (50, 59.99, "C"), (40, 49.99, "D"), (0, 39.99, "F"),
]

# ==============================================================================
# DATABASE LAYER
# ==============================================================================

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run(query, params=()):
    with closing(get_conn()) as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return cur.lastrowid


def fetch_all(query, params=()):
    with closing(get_conn()) as conn:
        cur = conn.execute(query, params)
        return [dict(r) for r in cur.fetchall()]


def fetch_one(query, params=()):
    with closing(get_conn()) as conn:
        cur = conn.execute(query, params)
        r = cur.fetchone()
        return dict(r) if r else None


def df(query, params=()):
    with closing(get_conn()) as conn:
        return pd.read_sql_query(query, conn, params=params)


def init_db():
    with closing(get_conn()) as conn:
        c = conn.cursor()

        c.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS sessions_meta (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            install_date TEXT NOT NULL,
            activated INTEGER DEFAULT 0,
            activation_date TEXT,
            expiry_date TEXT,
            license_key TEXT
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS license_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            license_key TEXT UNIQUE NOT NULL,
            used INTEGER DEFAULT 0,
            used_by_note TEXT,
            used_at TEXT
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            school_name TEXT DEFAULT 'Your School Name',
            address TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            email TEXT DEFAULT '',
            receipt_footer TEXT DEFAULT 'Thank you!',
            academic_session TEXT DEFAULT '2025-2026',
            logo_blob TEXT,
            theme TEXT DEFAULT 'Light'
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_name TEXT NOT NULL,
            section TEXT NOT NULL,
            academic_session TEXT NOT NULL,
            class_teacher_id INTEGER,
            UNIQUE(class_name, section, academic_session)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_no TEXT UNIQUE NOT NULL,
            student_id TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            dob TEXT,
            gender TEXT,
            blood_group TEXT,
            category TEXT,
            class_id INTEGER,
            roll_no TEXT,
            father_name TEXT,
            mother_name TEXT,
            guardian_phone TEXT,
            guardian_email TEXT,
            address TEXT,
            emergency_contact TEXT,
            transport_required INTEGER DEFAULT 0,
            route_id INTEGER,
            hostel_required INTEGER DEFAULT 0,
            photo_blob TEXT,
            documents_note TEXT,
            status TEXT DEFAULT 'Active',
            admission_date TEXT DEFAULT (date('now')),
            FOREIGN KEY(class_id) REFERENCES classes(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_code TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            gender TEXT,
            qualification TEXT,
            subject_specialization TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            joining_date TEXT DEFAULT (date('now')),
            experience_years REAL DEFAULT 0,
            salary REAL DEFAULT 0,
            status TEXT DEFAULT 'Active'
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_code TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            designation TEXT,
            phone TEXT,
            address TEXT,
            joining_date TEXT DEFAULT (date('now')),
            salary REAL DEFAULT 0,
            status TEXT DEFAULT 'Active'
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS staff_attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_type TEXT NOT NULL,
            person_id INTEGER NOT NULL,
            att_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(person_type, person_id, att_date)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS student_attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            att_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id),
            UNIQUE(student_id, att_date)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS fee_structure (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            fee_head TEXT NOT NULL,
            amount REAL NOT NULL,
            academic_session TEXT NOT NULL,
            FOREIGN KEY(class_id) REFERENCES classes(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS fee_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_no TEXT UNIQUE NOT NULL,
            student_id INTEGER NOT NULL,
            amount_paid REAL NOT NULL,
            discount REAL DEFAULT 0,
            fine REAL DEFAULT 0,
            payment_mode TEXT,
            fee_head TEXT,
            remarks TEXT,
            payment_date TEXT DEFAULT (date('now')),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS exam_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_name TEXT UNIQUE NOT NULL,
            academic_session TEXT NOT NULL
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS exam_subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            subject_name TEXT NOT NULL,
            max_marks REAL DEFAULT 100,
            UNIQUE(class_id, subject_name)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            marks_obtained REAL NOT NULL,
            FOREIGN KEY(exam_id) REFERENCES exam_types(id),
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(subject_id) REFERENCES exam_subjects(id),
            UNIQUE(exam_id, student_id, subject_id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS library_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            author TEXT,
            category TEXT,
            total_copies INTEGER DEFAULT 1,
            available_copies INTEGER DEFAULT 1
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS book_issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            student_id INTEGER,
            issued_to_name TEXT,
            issue_date TEXT DEFAULT (date('now')),
            due_date TEXT,
            return_date TEXT,
            fine REAL DEFAULT 0,
            status TEXT DEFAULT 'Issued',
            FOREIGN KEY(book_id) REFERENCES library_books(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS transport_vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_no TEXT UNIQUE NOT NULL,
            driver_name TEXT,
            driver_phone TEXT,
            capacity INTEGER
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS transport_routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_name TEXT NOT NULL,
            vehicle_id INTEGER,
            pickup_point TEXT,
            fare REAL DEFAULT 0,
            FOREIGN KEY(vehicle_id) REFERENCES transport_vehicles(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS hostel_rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT UNIQUE NOT NULL,
            room_type TEXT,
            capacity INTEGER DEFAULT 1,
            occupied INTEGER DEFAULT 0
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS hostel_allocations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            allocation_date TEXT DEFAULT (date('now')),
            status TEXT DEFAULT 'Active',
            FOREIGN KEY(room_id) REFERENCES hostel_rooms(id),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            notice_type TEXT DEFAULT 'Notice',
            notice_date TEXT DEFAULT (date('now')),
            posted_by TEXT
        )""")

        c.execute("""CREATE TABLE IF NOT EXISTS certificates_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            cert_type TEXT NOT NULL,
            issue_date TEXT DEFAULT (date('now')),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )""")

        conn.commit()

    seed_data()


def seed_data():
    # Default settings row
    if not fetch_one("SELECT * FROM settings WHERE id = 1"):
        run("INSERT INTO settings (id, school_name) VALUES (1, 'Your School Name')")

    # Default super admin
    if not fetch_one("SELECT * FROM users WHERE username = 'admin'"):
        run(
            "INSERT INTO users (username, password_hash, full_name, role, email) "
            "VALUES (?, ?, ?, ?, ?)",
            ("admin", hash_pw("admin123"), "System Administrator", "Super Admin", ""),
        )

    # Install date / trial tracking
    if not fetch_one("SELECT * FROM sessions_meta WHERE id = 1"):
        run(
            "INSERT INTO sessions_meta (id, install_date, activated) VALUES (1, ?, 0)",
            (date.today().isoformat(),),
        )

    # 25 unique license keys. If a license_keys.txt file ships alongside the
    # app (the normal case — it is generated once and distributed with the
    # installation package), those exact keys are loaded into the database so
    # the printed/handed-out keys always match what the software will accept.
    # If no file is present, a fresh set is generated and also written out to
    # license_keys.txt so an administrator can always find the valid keys.
    existing = fetch_one("SELECT COUNT(*) c FROM license_keys")
    if existing["c"] == 0:
        keys = load_or_create_license_key_file(TOTAL_LICENSE_KEYS)
        with closing(get_conn()) as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO license_keys (license_key) VALUES (?)",
                [(k,) for k in keys],
            )
            conn.commit()


def generate_license_keys(n):
    alphabet = string.ascii_uppercase + string.digits
    keys = set()
    while len(keys) < n:
        parts = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(4)]
        keys.add("EDU-" + "-".join(parts))
    return sorted(keys)


def load_or_create_license_key_file(n):
    """Return the n license keys the software should recognise.

    Reads them from LICENSE_KEY_FILE if that file exists (this is how the
    keys distributed with an installation package stay in sync with the
    database). Otherwise generates a fresh set and writes them to the file
    for the administrator's records.
    """
    if os.path.exists(LICENSE_KEY_FILE):
        with open(LICENSE_KEY_FILE, "r", encoding="utf-8") as f:
            keys = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        if keys:
            return keys

    keys = generate_license_keys(n)
    write_license_key_file(keys)
    return keys


def write_license_key_file(keys):
    with open(LICENSE_KEY_FILE, "w", encoding="utf-8") as f:
        f.write("EDUMANAGE PRO -- SOFTWARE LICENSE KEYS\n")
        f.write("Each key activates exactly ONE installation for 1 year from the\n")
        f.write("date it is entered on the Activation screen.\n")
        f.write("=" * 60 + "\n\n")
        for k in keys:
            f.write(k + "\n")


# ==============================================================================
# AUTH & LICENSE HELPERS
# ==============================================================================

def hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def authenticate(username, password):
    user = fetch_one(
        "SELECT * FROM users WHERE username = ? AND active = 1", (username,)
    )
    if user and user["password_hash"] == hash_pw(password):
        return user
    return None


SIGNUP_ROLES = [r for r in ROLES if r != "Super Admin"]


def signup_user(username, password, full_name, role, email=""):
    """Self-service account creation from the login screen.

    Returns (ok, message). "Super Admin" can never be created through
    signup — only through Settings > User Accounts by an existing Super
    Admin — so a public sign-up form can't be used to seize full control
    of the software.
    """
    username = (username or "").strip()
    full_name = (full_name or "").strip()

    if not username or not password or not full_name:
        return False, "Full Name, Username and Password are required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if role not in SIGNUP_ROLES:
        return False, "Please choose a valid role."
    if fetch_one("SELECT id FROM users WHERE username = ?", (username,)):
        return False, "That username is already taken. Please choose another."

    run(
        "INSERT INTO users (username, password_hash, full_name, role, email) VALUES (?,?,?,?,?)",
        (username, hash_pw(password), full_name, role, email.strip()),
    )
    return True, "Account created successfully! You can now sign in."


def set_user_active(user_id, active: bool):
    run("UPDATE users SET active = ? WHERE id = ?", (1 if active else 0, user_id))


def change_password(user_id, current_password, new_password, confirm_password):
    """Let a logged-in user change their own password. Returns (ok, message)."""
    user = fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    if not user:
        return False, "User not found."
    if user["password_hash"] != hash_pw(current_password):
        return False, "Your current password is incorrect."
    if new_password != confirm_password:
        return False, "New password and confirmation do not match."
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."
    if new_password == current_password:
        return False, "New password must be different from your current password."
    run("UPDATE users SET password_hash = ? WHERE id = ?", (hash_pw(new_password), user_id))
    return True, "Password changed successfully. Please use it the next time you sign in."


def has_access(role, module):
    perms = ROLE_PERMISSIONS.get(role, [])
    return perms == "ALL" or module in perms


def get_license_status():
    meta = fetch_one("SELECT * FROM sessions_meta WHERE id = 1")
    today = date.today()
    if meta["activated"] == 1:
        expiry = datetime.strptime(meta["expiry_date"], "%Y-%m-%d").date()
        if today > expiry:
            return {"status": "expired", "days_left": 0, "meta": meta}
        return {"status": "activated", "days_left": (expiry - today).days, "meta": meta}
    else:
        install = datetime.strptime(meta["install_date"], "%Y-%m-%d").date()
        elapsed = (today - install).days
        days_left = TRIAL_DAYS - elapsed
        if days_left <= 0:
            return {"status": "trial_expired", "days_left": 0, "meta": meta}
        return {"status": "trial", "days_left": days_left, "meta": meta}


def activate_license(key_input):
    key_row = fetch_one(
        "SELECT * FROM license_keys WHERE license_key = ?", (key_input.strip(),)
    )
    if not key_row:
        return False, "Invalid license key. Please check and try again."
    if key_row["used"] == 1:
        return False, "This license key has already been used on another installation."

    activation_date = date.today()
    expiry_date = activation_date + timedelta(days=LICENSE_VALIDITY_DAYS)

    run(
        "UPDATE license_keys SET used = 1, used_by_note = ?, used_at = ? WHERE id = ?",
        ("This installation", datetime.now().isoformat(), key_row["id"]),
    )
    run(
        "UPDATE sessions_meta SET activated = 1, activation_date = ?, expiry_date = ?, "
        "license_key = ? WHERE id = 1",
        (activation_date.isoformat(), expiry_date.isoformat(), key_row["license_key"]),
    )
    return True, f"License activated successfully! Valid until {expiry_date.strftime('%d %b %Y')}."


# ==============================================================================
# ID / CODE GENERATORS
# ==============================================================================

def next_admission_no():
    year = date.today().year
    row = fetch_one(
        "SELECT COUNT(*) c FROM students WHERE admission_no LIKE ?", (f"ADM{year}%",)
    )
    seq = row["c"] + 1
    return f"ADM{year}{seq:04d}"


def next_student_id():
    row = fetch_one("SELECT COUNT(*) c FROM students")
    seq = row["c"] + 1
    return f"STU{seq:05d}"


def next_employee_code(prefix, table):
    row = fetch_one(f"SELECT COUNT(*) c FROM {table}")
    seq = row["c"] + 1
    return f"{prefix}{seq:04d}"


def next_receipt_no():
    row = fetch_one("SELECT COUNT(*) c FROM fee_payments")
    seq = row["c"] + 1
    year = date.today().year
    return f"RCPT{year}{seq:05d}"


def next_book_code():
    row = fetch_one("SELECT COUNT(*) c FROM library_books")
    seq = row["c"] + 1
    return f"BK{seq:04d}"

