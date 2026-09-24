import sqlite3
import hashlib

DB_NAME = "users.db"


def init_users_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'user'
        )
    """)

    # Add email column if it does not exist
    try:
        cursor.execute(
            "ALTER TABLE users ADD COLUMN email TEXT"
        )
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def register_user(username, password, email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (username, password, email)
            VALUES (?, ?, ?)
            """,
            (username, hash_password(password), email)
        )

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT username, role
        FROM users
        WHERE username=? AND password=?
        """,
        (username, hash_password(password))
    )

    user = cursor.fetchone()
    conn.close()

    return user


def change_password(username, old_password, new_password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE username=? AND password=?
        """,
        (username, hash_password(old_password))
    )

    user = cursor.fetchone()

    if not user:
        conn.close()
        return False

    cursor.execute(
        """
        UPDATE users
        SET password=?
        WHERE username=?
        """,
        (hash_password(new_password), username)
    )

    conn.commit()
    conn.close()

    return True


# Find user through email
def get_user_by_email(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()
    conn.close()

    return user[0] if user else None


# Reset password after OTP verification
def reset_password_by_email(email, new_password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET password=?
        WHERE email=?
        """,
        (hash_password(new_password), email)
    )

    updated_rows = cursor.rowcount

    conn.commit()
    conn.close()

    return updated_rows > 0