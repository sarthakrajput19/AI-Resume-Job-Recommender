import sqlite3
from pathlib import Path


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "career_match.db"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():
    """
    Create and return a connection to the SQLite database.
    """
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def initialize_database():
    """
    Create all required tables if they do not already exist.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # USERS TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # -----------------------------------------------------
    # RESUMES TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT NOT NULL,
            resume_text TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # -----------------------------------------------------
    # ANALYSES TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER,
            ats_score REAL,
            top_job TEXT,
            top_match_score REAL,
            resume_strength TEXT,
            career_readiness TEXT,
            analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (resume_id) REFERENCES resumes(id)
        )
    """)

    # -----------------------------------------------------
    # JOB MATCHES TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id INTEGER,
            job_title TEXT NOT NULL,
            match_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            FOREIGN KEY (analysis_id) REFERENCES analyses(id)
        )
    """)

    # -----------------------------------------------------
    # SKILLS TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detected_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER,
            skill_name TEXT NOT NULL,
            FOREIGN KEY (resume_id) REFERENCES resumes(id)
        )
    """)

    # -----------------------------------------------------
    # LEARNING RECOMMENDATIONS TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id INTEGER,
            skill_name TEXT NOT NULL,
            FOREIGN KEY (analysis_id) REFERENCES analyses(id)
        )
    """)

    connection.commit()
    connection.close()


# =========================================================
# DATABASE STARTUP
# =========================================================

if __name__ == "__main__":
    initialize_database()
    print("✅ CareerMatch AI database initialized successfully.")
    print(f"📁 Database location: {DATABASE_PATH}")


    # =========================================================
# USER FUNCTIONS
# =========================================================

def create_user(name, email):
    """
    Create a new user or return the existing user's ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO users (name, email)
        VALUES (?, ?)
        """,
        (name, email)
    )

    connection.commit()

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    user = cursor.fetchone()

    connection.close()

    return user["id"]


# =========================================================
# RESUME FUNCTIONS
# =========================================================

# =========================================================
# RESUME FUNCTIONS
# =========================================================

def save_resume(user_id, file_name, resume_text):
    """
    Save a resume only if the same resume has not already
    been saved for the same user.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # CHECK FOR DUPLICATE RESUME
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM resumes
        WHERE user_id = ?
        AND file_name = ?
        AND resume_text = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (
            user_id,
            file_name,
            resume_text
        )
    )

    existing_resume = cursor.fetchone()

    if existing_resume:

        connection.close()

        return existing_resume["id"]

    # -----------------------------------------------------
    # SAVE NEW RESUME
    # -----------------------------------------------------

    cursor.execute(
        """
        INSERT INTO resumes (
            user_id,
            file_name,
            resume_text
        )
        VALUES (?, ?, ?)
        """,
        (
            user_id,
            file_name,
            resume_text
        )
    )

    connection.commit()

    resume_id = cursor.lastrowid

    connection.close()

    return resume_id


# =========================================================
# ANALYSIS FUNCTIONS
# =========================================================

# =========================================================
# ANALYSIS FUNCTIONS
# =========================================================

def save_analysis(
    resume_id,
    ats_score,
    top_job,
    top_match_score,
    resume_strength,
    career_readiness
):
    """
    Save an analysis only when an identical analysis
    does not already exist for the resume.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # CHECK FOR EXISTING ANALYSIS
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM analyses
        WHERE resume_id = ?
        AND ats_score = ?
        AND top_job = ?
        AND top_match_score = ?
        AND resume_strength = ?
        AND career_readiness = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (
            resume_id,
            ats_score,
            top_job,
            top_match_score,
            resume_strength,
            career_readiness
        )
    )

    existing_analysis = cursor.fetchone()

    if existing_analysis:

        connection.close()

        return existing_analysis["id"]

    # -----------------------------------------------------
    # SAVE NEW ANALYSIS
    # -----------------------------------------------------

    cursor.execute(
        """
        INSERT INTO analyses (
            resume_id,
            ats_score,
            top_job,
            top_match_score,
            resume_strength,
            career_readiness
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            resume_id,
            ats_score,
            top_job,
            top_match_score,
            resume_strength,
            career_readiness
        )
    )

    connection.commit()

    analysis_id = cursor.lastrowid

    connection.close()

    return analysis_id
    


# =========================================================
# HISTORY FUNCTIONS
# =========================================================

def get_user_history(user_id):
    """
    Get all resume analyses belonging to a user.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            resumes.id AS resume_id,
            resumes.file_name,
            resumes.uploaded_at,
            analyses.id AS analysis_id,
            analyses.ats_score,
            analyses.top_job,
            analyses.top_match_score,
            analyses.resume_strength,
            analyses.career_readiness,
            analyses.analyzed_at
        FROM resumes
        INNER JOIN analyses
            ON resumes.id = analyses.resume_id
        WHERE resumes.user_id = ?
        ORDER BY analyses.analyzed_at DESC
        """,
        (user_id,)
    )

    history = cursor.fetchall()

    connection.close()

    return history


def get_analysis_by_id(analysis_id):
    """
    Get a single analysis record.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            resumes.file_name,
            resumes.resume_text,
            analyses.*
        FROM analyses
        INNER JOIN resumes
            ON analyses.resume_id = resumes.id
        WHERE analyses.id = ?
        """,
        (analysis_id,)
    )

    analysis = cursor.fetchone()

    connection.close()

    return analysis


# =========================================================
# ALL RESUME HISTORY
# =========================================================

def get_all_history():
    """
    Get all users, resumes, and analysis records.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            users.id AS user_id,
            users.name,
            users.email,
            resumes.id AS resume_id,
            resumes.file_name,
            resumes.uploaded_at,
            analyses.id AS analysis_id,
            analyses.ats_score,
            analyses.top_job,
            analyses.top_match_score,
            analyses.resume_strength,
            analyses.career_readiness,
            analyses.analyzed_at
        FROM users
        INNER JOIN resumes
            ON users.id = resumes.user_id
        INNER JOIN analyses
            ON resumes.id = analyses.resume_id
        ORDER BY analyses.analyzed_at DESC
    """)

    history = cursor.fetchall()

    connection.close()

    return history

# =========================================================
# CLEAN DUPLICATE HISTORY
# =========================================================

def clean_duplicate_history():
    """
    Remove duplicate resume and analysis records while
    keeping the newest record.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # Remove duplicate analyses
    # -----------------------------------------------------

    cursor.execute("""
        DELETE FROM analyses
        WHERE id NOT IN (
            SELECT MAX(id)
            FROM analyses
            GROUP BY
                resume_id,
                ats_score,
                top_job,
                top_match_score,
                resume_strength,
                career_readiness
        )
    """)

    # -----------------------------------------------------
    # Remove duplicate resumes
    # -----------------------------------------------------

    cursor.execute("""
        DELETE FROM resumes
        WHERE id NOT IN (
            SELECT MAX(id)
            FROM resumes
            GROUP BY
                user_id,
                file_name,
                resume_text
        )
        AND id NOT IN (
            SELECT DISTINCT resume_id
            FROM analyses
        )
    """)

    connection.commit()
    connection.close()

    print("✅ Duplicate history cleaned successfully.")


    if __name__ == "__main__":
     initialize_database()
    clean_duplicate_history()
    print("✅ Database cleanup completed.")


    # =========================================================
# COMPLETE ANALYSIS DETAILS
# =========================================================

def get_complete_analysis(analysis_id):
    """
    Get complete analysis information for a previous report.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # BASIC ANALYSIS + RESUME + USER
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT
            users.name,
            users.email,
            resumes.file_name,
            resumes.resume_text,
            analyses.id AS analysis_id,
            analyses.resume_id,
            analyses.ats_score,
            analyses.top_job,
            analyses.top_match_score,
            analyses.resume_strength,
            analyses.career_readiness,
            analyses.analyzed_at
        FROM analyses

        INNER JOIN resumes
            ON analyses.resume_id = resumes.id

        INNER JOIN users
            ON resumes.user_id = users.id

        WHERE analyses.id = ?
        """,
        (analysis_id,)
    )

    analysis = cursor.fetchone()

    if analysis is None:
        connection.close()
        return None

    # -----------------------------------------------------
    # DETECTED SKILLS
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT skill_name
        FROM detected_skills
        WHERE resume_id = ?
        ORDER BY skill_name
        """,
        (analysis["resume_id"],)
    )

    detected_skills = [
        row["skill_name"]
        for row in cursor.fetchall()
    ]

    # -----------------------------------------------------
    # JOB MATCHES
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT
            job_title,
            match_score,
            matched_skills,
            missing_skills
        FROM job_matches
        WHERE analysis_id = ?
        ORDER BY match_score DESC
        """,
        (analysis_id,)
    )

    job_matches = cursor.fetchall()

    # -----------------------------------------------------
    # LEARNING RECOMMENDATIONS
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT skill_name
        FROM learning_recommendations
        WHERE analysis_id = ?
        ORDER BY id
        """,
        (analysis_id,)
    )

    learning_skills = [
        row["skill_name"]
        for row in cursor.fetchall()
    ]

    connection.close()

    return {
        "analysis": analysis,
        "detected_skills": detected_skills,
        "job_matches": job_matches,
        "learning_skills": learning_skills
    }

# =========================================================
# DETECTED SKILLS
# =========================================================

def save_detected_skills(resume_id, detected_skills):
    """
    Save all detected resume skills.
    """

    connection = get_connection()
    cursor = connection.cursor()

    for skill in detected_skills:

        cursor.execute(
            """
            INSERT INTO detected_skills (
                resume_id,
                skill_name
            )
            VALUES (?, ?)
            """,
            (
                resume_id,
                skill
            )
        )

    connection.commit()
    connection.close()