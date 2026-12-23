"""SQLite data-access helpers for the hospital appointment scheduler."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().with_name("clinic.db")


class DatabaseError(RuntimeError):
    """Raised when an appointment database operation fails."""


@contextmanager
def _connection():
    """Open a connection that is always closed and rolls back on failure."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def create_table():
    """Create the appointments table if it does not already exist."""
    query = """
        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            department TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """
    try:
        with _connection() as connection:
            connection.execute(query)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not create appointments table: {exc}") from exc


def add_appointment(patient_name, department, appointment_date, status):
    """Insert an appointment and return its generated appointment ID."""
    query = """
        INSERT INTO appointments
            (patient_name, department, appointment_date, status)
        VALUES (?, ?, ?, ?)
    """
    try:
        with _connection() as connection:
            cursor = connection.execute(
                query, (patient_name, department, appointment_date, status)
            )
            return cursor.lastrowid
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not add appointment: {exc}") from exc


def view_appointments():
    """Return all appointments as dictionaries, ordered by date and ID."""
    query = """
        SELECT appointment_id, patient_name, department, appointment_date, status
        FROM appointments
        ORDER BY appointment_date, appointment_id
    """
    try:
        with _connection() as connection:
            rows = connection.execute(query).fetchall()
            return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not retrieve appointments: {exc}") from exc


def get_total_appointments():
    """Return the number of appointments."""
    try:
        with _connection() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS total FROM appointments"
            ).fetchone()
            return row["total"]
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not count appointments: {exc}") from exc


def get_busiest_department():
    """Return the department with the most appointments, or None if empty."""
    query = """
        SELECT department, COUNT(*) AS appointment_count
        FROM appointments
        GROUP BY department
        ORDER BY appointment_count DESC, department ASC
        LIMIT 1
    """
    try:
        with _connection() as connection:
            row = connection.execute(query).fetchone()
            return row["department"] if row is not None else None
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not determine busiest department: {exc}") from exc


def get_status_summary():
    """Return a mapping of appointment statuses to their appointment counts."""
    query = """
        SELECT status, COUNT(*) AS appointment_count
        FROM appointments
        GROUP BY status
        ORDER BY status
    """
    try:
        with _connection() as connection:
            rows = connection.execute(query).fetchall()
            return {row["status"]: row["appointment_count"] for row in rows}
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not summarize appointment statuses: {exc}") from exc


def update_appointment_status(appointment_id, status):
    """Update an appointment's status; return False if its ID was not found."""
    query = "UPDATE appointments SET status = ? WHERE appointment_id = ?"
    try:
        with _connection() as connection:
            cursor = connection.execute(query, (status, appointment_id))
            return cursor.rowcount > 0
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update appointment status: {exc}") from exc


def delete_appointment(appointment_id):
    """Delete an appointment; return False if its ID was not found."""
    query = "DELETE FROM appointments WHERE appointment_id = ?"
    try:
        with _connection() as connection:
            cursor = connection.execute(query, (appointment_id,))
            return cursor.rowcount > 0
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not delete appointment: {exc}") from exc