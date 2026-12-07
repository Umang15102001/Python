"""SQLite storage for Yoobee student records."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "students.db"


def connect(db_path=None):
    """Open the database and ensure the students table exists."""
    path = Path(db_path) if db_path is not None else DB_PATH
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            age INTEGER NOT NULL CHECK (age > 0)
        )
        """
    )
    connection.commit()
    return connection


def _run(db_path, operation):
    """Run one transaction, then commit and close the connection."""
    connection = connect(db_path)
    try:
        with connection:
            return operation(connection)
    finally:
        connection.close()


def add_student(name, address, age, db_path=None):
    """Insert a student and return the new id."""
    def operation(connection):
        cursor = connection.execute(
            "INSERT INTO students (name, address, age) VALUES (?, ?, ?)",
            (name, address, age),
        )
        return cursor.lastrowid

    return _run(db_path, operation)


def update_student(student_id, address, age, db_path=None):
    """Update address and age. Return True when a row was changed."""
    def operation(connection):
        cursor = connection.execute(
            "UPDATE students SET address = ?, age = ? WHERE id = ?",
            (address, age, student_id),
        )
        return cursor.rowcount > 0

    return _run(db_path, operation)


def delete_student(student_id, db_path=None):
    """Delete a student by id. Return True when a row was removed."""
    def operation(connection):
        cursor = connection.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,),
        )
        return cursor.rowcount > 0

    return _run(db_path, operation)


def list_students(db_path=None):
    """Return every student, ordered by id."""
    def operation(connection):
        rows = connection.execute(
            """
            SELECT id, name, address, age
            FROM students
            ORDER BY id
            """
        ).fetchall()
        return [dict(row) for row in rows]

    return _run(db_path, operation)


def find_students_by_name(name, db_path=None):
    """Return every student whose name matches, ignoring case."""
    def operation(connection):
        rows = connection.execute(
            """
            SELECT id, name, address, age
            FROM students
            WHERE name LIKE ? COLLATE NOCASE
            ORDER BY id
            """,
            (f"%{name}%",),
        ).fetchall()
        return [dict(row) for row in rows]

    return _run(db_path, operation)
