"""Booking domain model and itemized FeeBreakdown value object."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from src.exceptions import ValidationError
from src.models.enums import BookingStatus


@dataclass(frozen=True)
class FeeBreakdown:
    """Immutable itemized summary of calculated rental charges."""

    duration_days: int
    base_fee: float
    dynamic_adjustment: float
    add_on_fee: float
    discount_amount: float
    tax_amount: float
    total_fee: float
    notes: tuple[str, ...] = field(default_factory=tuple)


class Booking:
    """Represents a customer's rental reservation request and lifecycle state."""

    def __init__(
        self,
        customer_id: int,
        car_id: int,
        start_date: date,
        end_date: date,
        driver_license_snapshot: str,
        pickup_notes: str = "",
        add_ons: list[str] | None = None,
        fee_breakdown: FeeBreakdown | None = None,
        status: BookingStatus | str = BookingStatus.PENDING,
        admin_comment: str = "",
        booking_id: int | None = None,
        created_at: str | None = None,
        updated_at: str | None = None,
        car_label: str = "",
        customer_name: str = "",
    ) -> None:
        if end_date < start_date:
            raise ValidationError("End date cannot be earlier than start date.")
        if not driver_license_snapshot.strip():
            raise ValidationError("Driver license number is required to place a booking.")

        self._booking_id = booking_id
        self._customer_id = customer_id
        self._car_id = car_id
        self._start_date = start_date
        self._end_date = end_date
        self._driver_license_snapshot = driver_license_snapshot.strip()
        self._pickup_notes = pickup_notes.strip()
        self._add_ons = list(add_ons or [])
        self._fee_breakdown = fee_breakdown
        self._status = status if isinstance(status, BookingStatus) else BookingStatus(str(status))
        self._admin_comment = admin_comment.strip()
        now = datetime.now().isoformat(timespec="seconds")
        self._created_at = created_at or now
        self._updated_at = updated_at or now
        # Transient display helpers populated by joined repository queries
        self.car_label = car_label
        self.customer_name = customer_name

    @property
    def booking_id(self) -> int | None:
        """Return persistent booking ID."""
        return self._booking_id

    @booking_id.setter
    def booking_id(self, value: int) -> None:
        self._booking_id = value

    @property
    def customer_id(self) -> int:
        """Return owning customer ID."""
        return self._customer_id

    @property
    def car_id(self) -> int:
        """Return reserved car ID."""
        return self._car_id

    @property
    def start_date(self) -> date:
        """Return rental start date (inclusive)."""
        return self._start_date

    @property
    def end_date(self) -> date:
        """Return rental end date (inclusive)."""
        return self._end_date

    @property
    def duration_days(self) -> int:
        """Return inclusive rental duration in days (minimum 1)."""
        return (self._end_date - self._start_date).days + 1

    @property
    def driver_license_snapshot(self) -> str:
        """Return driver license recorded at booking time."""
        return self._driver_license_snapshot

    @property
    def pickup_notes(self) -> str:
        """Return optional pickup/delivery notes."""
        return self._pickup_notes

    @property
    def add_ons(self) -> list[str]:
        """Return selected optional add-on services."""
        return list(self._add_ons)

    @property
    def fee_breakdown(self) -> FeeBreakdown | None:
        """Return calculated fee breakdown."""
        return self._fee_breakdown

    @fee_breakdown.setter
    def fee_breakdown(self, value: FeeBreakdown) -> None:
        self._fee_breakdown = value

    @property
    def total_fee(self) -> float:
        """Return final total rental fee."""
        return self._fee_breakdown.total_fee if self._fee_breakdown else 0.0

    @property
    def status(self) -> BookingStatus:
        """Return current booking workflow status."""
        return self._status

    @status.setter
    def status(self, value: BookingStatus) -> None:
        self._status = value
        self._updated_at = datetime.now().isoformat(timespec="seconds")

    @property
    def admin_comment(self) -> str:
        """Return administrator review comment."""
        return self._admin_comment

    @admin_comment.setter
    def admin_comment(self, value: str) -> None:
        self._admin_comment = value.strip()

    @property
    def created_at(self) -> str:
        """Return creation timestamp."""
        return self._created_at

    @property
    def updated_at(self) -> str:
        """Return last update timestamp."""
        return self._updated_at
