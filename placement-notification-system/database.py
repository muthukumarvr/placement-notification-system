import sqlite3
import os

# Get the exact path of THIS file (database.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Create the database file right next to this script
DB_NAME = os.path.join(BASE_DIR, "placement.db")

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                cgpa REAL NOT NULL,
                department TEXT NOT NULL,
                skills TEXT
            )
        ''')
        # Placements table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS placements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                required_cgpa REAL NOT NULL,
                required_skills TEXT,
                departments TEXT,
                date TEXT,
                venue TEXT,
                registration_link TEXT
            )
        ''')
        # Notifications log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                placement_id INTEGER,
                student_id INTEGER,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(placement_id) REFERENCES placements(id),
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        ''')
        conn.commit()

# CRUD helpers (keep these exactly as before)
def add_student(name, email, cgpa, department, skills):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (name, email, cgpa, department, skills) VALUES (?, ?, ?, ?, ?)",
            (name, email, cgpa, department, skills)
        )
        conn.commit()
        return cursor.lastrowid

def get_all_students():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        return cursor.fetchall()

def add_placement(company, role, required_cgpa, required_skills, departments, date, venue, registration_link):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO placements 
               (company, role, required_cgpa, required_skills, departments, date, venue, registration_link)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (company, role, required_cgpa, required_skills, departments, date, venue, registration_link)
        )
        conn.commit()
        return cursor.lastrowid

def get_placement(placement_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM placements WHERE id = ?", (placement_id,))
        return cursor.fetchone()

def log_notification(placement_id, student_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notifications (placement_id, student_id) VALUES (?, ?)",
            (placement_id, student_id)
        )
        conn.commit()