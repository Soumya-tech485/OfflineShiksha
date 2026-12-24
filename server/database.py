"""SQLite storage for students, quiz results, mastery tracking, doubts, and sync."""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sarthi.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def _ensure_column(conn, table, col, ddl):
    cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")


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
        misconception_id TEXT, ts TEXT, client_uid TEXT);
    CREATE TABLE IF NOT EXISTS mastery(
        student_code TEXT, concept_id TEXT,
        p_known REAL DEFAULT 0.3, attempts INTEGER DEFAULT 0,
        PRIMARY KEY(student_code, concept_id));
    CREATE TABLE IF NOT EXISTS doubts_solved(
        student_code TEXT, capsule_id TEXT, concept_id TEXT,
        misconception_id TEXT, pts INTEGER DEFAULT 15, ts TEXT,
        PRIMARY KEY(student_code, concept_id, misconception_id));
    CREATE TABLE IF NOT EXISTS tests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_code TEXT, grade TEXT, chapter_id TEXT, title TEXT,
        total INT, correct INT, pts INT, ts TEXT, client_uid TEXT);
    CREATE TABLE IF NOT EXISTS test_items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        test_id INT, qid TEXT, concept_id TEXT, chosen INT, correct INT,
        q_en TEXT, q_hi TEXT, sol_en TEXT, sol_hi TEXT, ans TEXT);
    CREATE TABLE IF NOT EXISTS plan_items(
        student_code TEXT, day INT, kind TEXT, done INT DEFAULT 0,
        custom_en TEXT, custom_hi TEXT, ts TEXT,
        PRIMARY KEY(student_code, day, kind));
    """)
    _ensure_column(conn, "results", "client_uid", "TEXT")
    _ensure_column(conn, "tests", "client_uid", "TEXT")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_results_uid ON results(client_uid) WHERE client_uid IS NOT NULL AND client_uid != ''")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_tests_uid ON tests(client_uid) WHERE client_uid IS NOT NULL AND client_uid != ''")
    conn.commit()
    conn.close()


def register_student(code, name, grade="7"):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO students(code,name,grade,created) VALUES(?,?,?,?)",
            (code.strip(), name.strip(), str(grade), datetime.now().isoformat()),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def save_result(student_code, capsule_id, question_id, concept_id, chosen, correct, misconception_id, client_uid=""):
    conn = get_conn()
    try:
        if client_uid:
            exists = conn.execute("SELECT 1 FROM results WHERE client_uid=?", (client_uid,)).fetchone()
            if exists:
                return False
        conn.execute(
            "INSERT INTO results(student_code,capsule_id,question_id,concept_id,chosen,correct,misconception_id,ts,client_uid) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (student_code, capsule_id, question_id, concept_id, chosen, int(bool(correct)),
             misconception_id, datetime.now().isoformat(), client_uid or None),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def update_mastery(student_code, concept_id, correct):
    p_slip, p_guess, p_learn = 0.1, 0.25, 0.2
    conn = get_conn()
    row = conn.execute(
        "SELECT p_known, attempts FROM mastery WHERE student_code=? AND concept_id=?",
        (student_code, concept_id),
    ).fetchone()
    p_known = row[0] if row else 0.3
    attempts = row[1] if row else 0
    if correct:
        likelihood = (p_known * (1 - p_slip)) / (p_known * (1 - p_slip) + (1 - p_known) * p_guess)
    else:
        likelihood = (p_known * p_slip) / (p_known * p_slip + (1 - p_known) * (1 - p_guess))
    p_known = likelihood + (1 - likelihood) * p_learn
    attempts += 1
    conn.execute(
        "INSERT INTO mastery(student_code,concept_id,p_known,attempts) VALUES(?,?,?,?) "
        "ON CONFLICT(student_code,concept_id) DO UPDATE SET p_known=?, attempts=?",
        (student_code, concept_id, p_known, attempts, p_known, attempts),
    )
    conn.commit()
    conn.close()


def get_heatmap():
    conn = get_conn()
    rows = conn.execute("""
        SELECT misconception_id, COUNT(*) as cnt FROM results
        WHERE misconception_id IS NOT NULL AND misconception_id != ''
        GROUP BY misconception_id ORDER BY cnt DESC LIMIT 12
    """).fetchall()
    conn.close()
    return rows


def get_students():
    conn = get_conn()
    rows = conn.execute("SELECT code, name, grade FROM students ORDER BY grade, code").fetchall()
    conn.close()
    return rows


def get_mastery_map(student_code):
    conn = get_conn()
    rows = conn.execute(
        "SELECT concept_id, p_known, attempts FROM mastery WHERE student_code=? ORDER BY p_known ASC",
        (student_code,),
    ).fetchall()
    conn.close()
    return rows


def who_needs_help():
    conn = get_conn()
    rows = conn.execute("""
        SELECT student_code, concept_id, p_known, attempts FROM mastery
        WHERE p_known < 0.5 AND attempts >= 2 ORDER BY p_known ASC
    """).fetchall()
    conn.close()
    return rows
