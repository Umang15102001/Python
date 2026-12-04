"""Booking repository handling reservation persistence and overlap queries."""

from __future__ import annotations

import json
import sqlite3
from datetime import date

from src.models.booking import Booking, FeeBreakdown
from src.models.enums import BookingStatus
from src.repositories.base_repository import BaseRepository


class BookingRepository(BaseRepository):
    """SQLite persistence and conflict checks for Booking records."""

    @staticmethod
    def _row_to_booking(row: sqlite3.Row) -> Booking:
        """Hydrate a Booking entity including its FeeBreakdown value object."""
        add_ons = json.loads(row["add_ons_json"] or "[]")
        fee_notes = tuple(json.loads(row["fee_notes_json"] or "[]"))
        breakdown = FeeBreakdown(
            duration_days=row["duration_days"],
            base_fee=row["base_fee"],
            dynamic_adjustment=row["dynamic_adjustment"],
            add_on_fee=row["add_on_fee"],
            discount_amount=row["discount_amount"],
            tax_amount=row["tax_amount"],
            total_fee=row["total_fee"],
            notes=fee_notes,
        )
        keys = row.keys()
        car_label = row["car_label"] if "car_label" in keys else ""
        customer_name = row["customer_name"] if "customer_name" in keys else ""
        return Booking(
            booking_id=row["id"],
            customer_id=row["customer_id"],
            car_id=row["car_id"],
            start_date=date.fromisoformat(row["start_date"]),
            end_date=date.fromisoformat(row["end_date"]),
            driver_license_snapshot=row["driver_license_snapshot"],
            pickup_notes=row["pickup_notes"],
            add_ons=add_ons,
            fee_breakdown=breakdown,
            status=BookingStatus(row["status"]),
            admin_comment=row["admin_comment"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            car_label=car_label,
            customer_name=customer_name,
        )

    def create(self, booking: Booking) -> Booking:
        """Persist a new booking record and assign its generated ID."""
        fb = booking.fee_breakdown
        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO bookings (
                    customer_id, car_id, start_date, end_date, driver_license_snapshot,
                    pickup_notes, add_ons_json, duration_days, base_fee, dynamic_adjustment,
                    add_on_fee, discount_amount, tax_amount, total_fee, fee_notes_json,
                    status, admin_comment, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    booking.customer_id,
                    booking.car_id,
                    booking.start_date.isoformat(),
                    booking.end_date.isoformat(),
                    booking.driver_license_snapshot,
                    booking.pickup_notes,
                    json.dumps(booking.add_ons),
                    fb.duration_days if fb else booking.duration_days,
                    fb.base_fee if fb else 0.0,
                    fb.dynamic_adjustment if fb else 0.0,
                    fb.add_on_fee if fb else 0.0,
                    fb.discount_amount if fb else 0.0,
                    fb.tax_amount if fb else 0.0,
                    fb.total_fee if fb else 0.0,
                    json.dumps(list(fb.notes)) if fb else "[]",
                    booking.status.value,
                    booking.admin_comment,
                    booking.created_at,
                    booking.updated_at,
                ),
            )
            booking.booking_id = int(cursor.lastrowid)
        return booking

    def get_by_id(self, booking_id: int) -> Booking | None:
        """Fetch a booking joined with car and customer labels."""
        row = self.conn.execute(
            """
            SELECT b.*,
                   (c.year || ' ' || c.make || ' ' || c.model) AS car_label,
                   u.full_name AS customer_name
            FROM bookings b
            JOIN cars c ON c.id = b.car_id
            JOIN users u ON u.id = b.customer_id
            WHERE b.id = ?
            """,
            (booking_id,),
        ).fetchone()
        return self._row_to_booking(row) if row else None

    def list_by_customer(self, customer_id: int) -> list[Booking]:
        """List all bookings owned by a specific customer, newest first."""
        rows = self.conn.execute(
            """
            SELECT b.*,
                   (c.year || ' ' || c.make || ' ' || c.model) AS car_label,
                   u.full_name AS customer_name
            FROM bookings b
            JOIN cars c ON c.id = b.car_id
            JOIN users u ON u.id = b.customer_id
            WHERE b.customer_id = ?
            ORDER BY b.id DESC
            """,
            (customer_id,),
        ).fetchall()
        return [self._row_to_booking(r) for r in rows]

    def list_all(self, status_filter: BookingStatus | None = None) -> list[Booking]:
        """List all bookings optionally filtered by workflow status."""
        if status_filter is not None:
            rows = self.conn.execute(
                """
                SELECT b.*,
                       (c.year || ' ' || c.make || ' ' || c.model) AS car_label,
                       u.full_name AS customer_name
                FROM bookings b
                JOIN cars c ON c.id = b.car_id
                JOIN users u ON u.id = b.customer_id
                WHERE b.status = ?
                ORDER BY b.id DESC
                """,
                (status_filter.value,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT b.*,
                       (c.year || ' ' || c.make || ' ' || c.model) AS car_label,
                       u.full_name AS customer_name
                FROM bookings b
                JOIN cars c ON c.id = b.car_id
                JOIN users u ON u.id = b.customer_id
                ORDER BY b.id DESC
                """
            ).fetchall()
        return [self._row_to_booking(r) for r in rows]

    def has_approved_overlap(
        self,
        car_id: int,
        start_date: date,
        end_date: date,
        exclude_booking_id: int | None = None,
    ) -> bool:
        """Check if an approved booking overlaps [start_date, end_date] for a car."""
        sql = """
            SELECT 1 FROM bookings
            WHERE car_id = ?
              AND status = 'APPROVED'
              AND start_date <= ?
              AND end_date >= ?
        """
        params: list[object] = [car_id, end_date.isoformat(), start_date.isoformat()]
        if exclude_booking_id is not None:
            sql += " AND id != ?"
            params.append(exclude_booking_id)
        return self.conn.execute(sql, tuple(params)).fetchone() is not None

    def has_active_approved_for_car(self, car_id: int) -> bool:
        """Return True if a car has any APPROVED bookings."""
        row = self.conn.execute(
            "SELECT 1 FROM bookings WHERE car_id = ? AND status = 'APPROVED' LIMIT 1",
            (car_id,),
        ).fetchone()
        return row is not None

    def update_status(
        self,
        booking_id: int,
        new_status: BookingStatus,
        admin_comment: str,
        updated_at: str,
    ) -> None:
        """Update booking status and administrator notes."""
        with self.conn:
            self.conn.execute(
                """
                UPDATE bookings
                SET status = ?, admin_comment = ?, updated_at = ?
                WHERE id = ?
                """,
                (new_status.value, admin_comment, updated_at, booking_id),
            )
