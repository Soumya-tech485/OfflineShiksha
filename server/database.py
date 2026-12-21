"""SQLite storage for students, quiz results, mastery tracking."""
import sqlite3, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sarthi.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE, name TEXT, grade TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_code TEXT, capsule_id TEXT, question_id TEXT,
        concept_id TEXT, chosen INTEGER, correct INTEGER,
        misconception_id TEXT, ts TEXT);
    CREATE TABLE IF NOT EXISTS mastery(
        student_code TEXT, concept_id TEXT,
        p_known REAL DEFAULT 0.3, attempts INTEGER DEFAULT 0,
        PRIMARY KEY(student_code, concept_id));
    """)
    conn.commit()
    conn.close()

def register_student(code, name, grade="7"):
    conn = get_conn()
    try:
        conn.execute("INSERT INTO students(code,name,grade,created) VALUES(?,?,?,?)",
                     (code, name, grade, datetime.now().isoformat()))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def save_result(student_code, capsule_id, question_id, concept_id, chosen, correct, misconception_id):
    conn = get_conn()
    conn.execute(
        "INSERT INTO results(student_code,capsule_id,question_id,concept_id,chosen,correct,misconception_id,ts) VALUES(?,?,?,?,?,?,?,?)",
        (student_code, capsule_id, question_id, concept_id, chosen, correct, misconception_id, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def update_mastery(student_code, concept_id, correct):
    p_slip, p_guess, p_learn = 0.1, 0.25, 0.2
    conn = get_conn()
    row = conn.execute("SELECT p_known, attempts FROM mastery WHERE student_code=? AND concept_id=?",
                       (student_code, concept_id)).fetchone()
    p_known = row[0] if row else 0.3
    attempts = row[1] if row else 0
    if correct:
        likelihood = (p_known * (1 - p_slip)) / (p_known * (1 - p_slip) + (1 - p_known) * p_guess)
    else:
        likelihood = (p_known * p_slip) / (p_known * p_slip + (1 - p_known) * (1 - p_guess))
    p_known = likelihood + (1 - likelihood) * p_learn
    attempts += 1
    conn.execute("INSERT INTO mastery(student_code,concept_id,p_known,attempts) VALUES(?,?,?,?) "
                 "ON CONFLICT(student_code,concept_id) DO UPDATE SET p_known=?, attempts=?",
                 (student_code, concept_id, p_known, attempts, p_known, attempts))
    conn.commit()
    conn.close()

def get_heatmap():
    conn = get_conn()
    rows = conn.execute("""
        SELECT misconception_id, COUNT(*) as cnt FROM results
        WHERE misconception_id IS NOT NULL AND misconception_id != ''
        GROUP BY misconception_id ORDER BY cnt DESC LIMIT 10
    """).fetchall()
    conn.close()
    return rows

def get_students():
    conn = get_conn()
    rows = conn.execute("SELECT code, name, grade FROM students").fetchall()
    conn.close()
    return rows

def get_mastery_map(student_code):
    conn = get_conn()
    rows = conn.execute("SELECT concept_id, p_known, attempts FROM mastery WHERE student_code=?",
                        (student_code,)).fetchall()
    conn.close()
    return rows

def who_needs_help():
    conn = get_conn()
    rows = conn.execute("""
        SELECT student_code, concept_id, p_known, attempts FROM mastery
        WHERE p_known < 0.5 AND attempts >= 3 ORDER BY p_known ASC
    """).fetchall()
    conn.close()
    return rows
