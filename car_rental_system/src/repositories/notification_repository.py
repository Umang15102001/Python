"""Notification and Waitlist repository backing Observer event persistence."""

from __future__ import annotations

from src.models.notification import Notification, WaitlistEntry
from src.repositories.base_repository import BaseRepository


class NotificationRepository(BaseRepository):
    """SQLite persistence for user notifications and car waitlist entries."""

    def create_notification(self, notification: Notification) -> Notification:
        """Insert a new user notification."""
        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO notifications (user_id, message, event_type, is_read, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    notification.user_id,
                    notification.message,
                    notification.event_type,
                    int(notification.is_read),
                    notification.created_at,
                ),
            )
            notification.notification_id = int(cursor.lastrowid)
        return notification

    def list_for_user(self, user_id: int, unread_only: bool = False) -> list[Notification]:
        """List notifications belonging to a specific user, newest first."""
        sql = "SELECT * FROM notifications WHERE user_id = ?"
        if unread_only:
            sql += " AND is_read = 0"
        sql += " ORDER BY id DESC"
        rows = self.conn.execute(sql, (user_id,)).fetchall()
        return [
            Notification(
                notification_id=r["id"],
                user_id=r["user_id"],
                message=r["message"],
                event_type=r["event_type"],
                is_read=bool(r["is_read"]),
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def mark_all_read(self, user_id: int) -> None:
        """Mark all notifications for a user as read."""
        with self.conn:
            self.conn.execute(
                "UPDATE notifications SET is_read = 1 WHERE user_id = ?",
                (user_id,),
            )

    def add_to_waitlist(self, entry: WaitlistEntry) -> WaitlistEntry:
        """Add a customer to a car's waitlist (idempotent)."""
        with self.conn:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO waitlist (customer_id, car_id, created_at)
                VALUES (?, ?, ?)
                """,
                (entry.customer_id, entry.car_id, entry.created_at),
            )
            row = self.conn.execute(
                "SELECT id FROM waitlist WHERE customer_id = ? AND car_id = ?",
                (entry.customer_id, entry.car_id),
            ).fetchone()
            if row:
                entry.waitlist_id = int(row["id"])
        return entry

    def get_waitlist_by_car(self, car_id: int) -> list[WaitlistEntry]:
        """Retrieve all customers watching a specific car."""
        rows = self.conn.execute(
            "SELECT * FROM waitlist WHERE car_id = ? ORDER BY id ASC",
            (car_id,),
        ).fetchall()
        return [
            WaitlistEntry(
                waitlist_id=r["id"],
                customer_id=r["customer_id"],
                car_id=r["car_id"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def list_waitlist_for_customer(self, customer_id: int) -> list[WaitlistEntry]:
        """List waitlisted cars for a customer."""
        rows = self.conn.execute(
            """
            SELECT w.*, (c.year || ' ' || c.make || ' ' || c.model) AS car_label
            FROM waitlist w
            JOIN cars c ON c.id = w.car_id
            WHERE w.customer_id = ?
            ORDER BY w.id DESC
            """,
            (customer_id,),
        ).fetchall()
        return [
            WaitlistEntry(
                waitlist_id=r["id"],
                customer_id=r["customer_id"],
                car_id=r["car_id"],
                created_at=r["created_at"],
                car_label=r["car_label"],
            )
            for r in rows
        ]

    def clear_waitlist_for_car(self, car_id: int) -> None:
        """Remove waitlist entries for a car once alerts have been dispatched."""
        with self.conn:
            self.conn.execute("DELETE FROM waitlist WHERE car_id = ?", (car_id,))
