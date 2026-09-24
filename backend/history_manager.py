import sqlite3
from datetime import datetime


DB_NAME = "resume_history.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            resume_name TEXT,
            upload_time TEXT,
            ats_score REAL,
            best_job TEXT,
            match_score REAL,
            report TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_history(
    user_name,
    resume_name,
    ats_score,
    best_job,
    match_score,
    report
):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    upload_time = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    cursor.execute("""
        INSERT INTO resume_history
        (user_name, resume_name, upload_time, ats_score,
         best_job, match_score, report)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_name,
        resume_name,
        upload_time,
        ats_score,
        best_job,
        match_score,
        report
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_name, resume_name, upload_time,
               ats_score, best_job, match_score
        FROM resume_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


def get_report(record_id):
    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()
    cursor.execute("""
        SELECT report
        FROM resume_history
        WHERE id = ?
    """, (record_id,))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else ""


def delete_history(record_id):
    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM resume_history
        WHERE id = ?
    """, (record_id,))

    conn.commit()
    conn.close()