"""User repository handling persistence and Factory-backed hydration."""

from __future__ import annotations

import sqlite3

from src.models.enums import UserRole
from src.models.user import Admin, Customer, User
from src.patterns.user_factory import UserFactory
from src.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):
    """SQLite persistence operations for Customer and Admin user entities."""

    @staticmethod
    def _row_to_user(row: sqlite3.Row) -> User:
        """Hydrate a User subclass using the UserFactory."""
        return UserFactory.create_user(
            row["role"],
            {
                "user_id": row["id"],
                "username": row["username"],
                "email": row["email"],
                "password_hash": row["password_hash"],
                "salt": row["salt"],
                "full_name": row["full_name"],
                "driver_license": row["driver_license"],
                "phone": row["phone"],
                "loyalty_points": row["loyalty_points"],
                "staff_id": row["staff_id"],
                "department": row["department"],
                "created_at": row["created_at"],
            },
        )

    def create(self, user: User) -> User:
        """Insert a new Customer or Admin record and assign its generated ID."""
        driver_license = user.driver_license if isinstance(user, Customer) else ""
        phone = user.phone if isinstance(user, Customer) else ""
        loyalty_points = user.loyalty_points if isinstance(user, Customer) else 0
        staff_id = user.staff_id if isinstance(user, Admin) else ""
        department = user.department if isinstance(user, Admin) else ""

        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO users (
                    username, email, password_hash, salt, role, full_name,
                    driver_license, phone, loyalty_points, staff_id, department, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user.username,
                    user.email,
                    user.password_hash,
                    user.salt,
                    user.role.value,
                    user.full_name,
                    driver_license,
                    phone,
                    loyalty_points,
                    staff_id,
                    department,
                    user.created_at,
                ),
            )
            user.user_id = int(cursor.lastrowid)
        return user

    def get_by_id(self, user_id: int) -> User | None:
        """Fetch a user by primary key."""
        row = self.conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return self._row_to_user(row) if row else None

    def get_by_username(self, username: str) -> User | None:
        """Fetch a user by exact username (case-insensitive)."""
        row = self.conn.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?)",
            (username.strip(),),
        ).fetchone()
        return self._row_to_user(row) if row else None

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalized email."""
        row = self.conn.execute(
            "SELECT * FROM users WHERE LOWER(email) = LOWER(?)",
            (email.strip(),),
        ).fetchone()
        return self._row_to_user(row) if row else None

    def list_admins(self) -> list[Admin]:
        """Return all administrator accounts."""
        rows = self.conn.execute(
            "SELECT * FROM users WHERE role = ? ORDER BY id ASC",
            (UserRole.ADMIN.value,),
        ).fetchall()
        return [u for u in (self._row_to_user(r) for r in rows) if isinstance(u, Admin)]

    def add_loyalty_points(self, customer_id: int, points_delta: int) -> None:
        """Increment a customer's accumulated loyalty points."""
        with self.conn:
            self.conn.execute(
                "UPDATE users SET loyalty_points = MAX(0, loyalty_points + ?) WHERE id = ?",
                (points_delta, customer_id),
            )

    def count_users(self) -> int:
        """Return total number of registered accounts."""
        row = self.conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()
        return int(row["cnt"]) if row else 0
