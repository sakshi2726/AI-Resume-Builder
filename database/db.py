import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from config import DB_PATH


class DatabaseError(Exception):
    """Raised when a database action fails."""


@contextmanager
def get_connection():
    """Open a connection, save changes, and always close it."""
    conn = None
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        yield conn
        conn.commit()
    except (sqlite3.Error, OSError) as error:
        if conn:
            conn.rollback()
        raise DatabaseError(f"Database problem: {error}") from error
    finally:
        if conn:
            conn.close()


def init_db() -> None:
    """Create the table if it does not exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                job_role TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def save_resume(data: dict, resume_id: int | None = None) -> int:
    """Add a new resume, or update one if resume_id is given."""
    now = datetime.now().isoformat(timespec="seconds")
    values = (
        data.get("full_name", "").strip(),
        data.get("email", "").strip(),
        data.get("job_role", "").strip(),
        json.dumps(data, ensure_ascii=False),
    )

    with get_connection() as conn:
        if resume_id is None:
            cursor = conn.execute(
                """
                INSERT INTO resumes
                (full_name, email, job_role, data, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (*values, now, now),
            )
            return cursor.lastrowid

        cursor = conn.execute(
            """
            UPDATE resumes
            SET full_name = ?, email = ?, job_role = ?, data = ?, updated_at = ?
            WHERE id = ?
            """,
            (*values, now, resume_id),
        )
        if cursor.rowcount == 0:
            raise DatabaseError("This resume no longer exists.")
        return resume_id


def list_resumes() -> list[dict]:
    """Return a short list of saved resumes, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, full_name, job_role, updated_at "
            "FROM resumes ORDER BY updated_at DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def get_resume(resume_id: int) -> dict | None:
    """Return the full data of one resume, or None if not found."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT data FROM resumes WHERE id = ?", (resume_id,)
        ).fetchone()

    if row is None:
        return None
    try:
        return json.loads(row["data"])
    except json.JSONDecodeError as error:
        raise DatabaseError("Saved resume data is damaged.") from error


def delete_resume(resume_id: int) -> None:
    """Delete one resume."""
    with get_connection() as conn:
        conn.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))