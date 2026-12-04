"""Tests for Rental Booking creation, overlap prevention, and Admin approval/rejection."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from src.app_context import AppContext
from src.exceptions import AuthorizationError, ConflictError, ValidationError
from src.models.enums import BookingStatus
from src.models.user import Admin, Customer


def test_booking_lifecycle_approve_and_complete(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Verify booking submission, admin approval, observer notification, and return."""
    ctx, admin, customer = seeded_ctx
    start = date.today() + timedelta(days=1)
    end = start + timedelta(days=2)  # 3 days

    booking = ctx.booking_service.create_booking(
        customer=customer,
        car_id=1,
        start_date=start,
        end_date=end,
        driver_license="DL-998877",
        add_ons=["Full Insurance"],
    )
    assert booking.booking_id is not None
    assert booking.status == BookingStatus.PENDING
    assert booking.total_fee > 0

    approved = ctx.booking_service.approve_booking(admin, booking.booking_id, "Enjoy your trip!")
    assert approved.status == BookingStatus.APPROVED
    assert not ctx.car_service.get_car(1).available_now

    # Customer should receive Observer notifications for creation and approval
    notifs = ctx.innovation_service.get_notifications(customer)
    assert any("APPROVED" in n.message for n in notifs)

    completed = ctx.booking_service.complete_booking(
        admin, booking.booking_id, trip_mileage_added=350
    )
    assert completed.status == BookingStatus.COMPLETED
    assert ctx.car_service.get_car(1).mileage == 12350


def test_booking_reject_and_duration_constraints(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Verify min/max duration validation and admin rejection workflow."""
    ctx, admin, customer = seeded_ctx
    # Car #2 (Tesla) requires min_rent_period=2
    start = date.today() + timedelta(days=1)
    with pytest.raises(ValidationError):
        ctx.booking_service.create_booking(customer, 2, start, start, "DL-998877")

    booking = ctx.booking_service.create_booking(
        customer,
        2,
        start,
        start + timedelta(days=2),
        "DL-998877",
    )
    assert booking.booking_id is not None

    with pytest.raises(AuthorizationError):
        ctx.booking_service.reject_booking(customer, booking.booking_id)

    rejected = ctx.booking_service.reject_booking(admin, booking.booking_id, "Credit hold failed")
    assert rejected.status == BookingStatus.REJECTED
    assert rejected.admin_comment == "Credit hold failed"


def test_booking_conflict_and_customer_cancel(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Ensure overlapping bookings on an approved car fail and pending ones can cancel."""
    ctx, admin, customer = seeded_ctx
    start = date.today() + timedelta(days=3)
    end = start + timedelta(days=2)

    b1 = ctx.booking_service.create_booking(customer, 1, start, end, "DL-998877")
    assert b1.booking_id is not None
    ctx.booking_service.approve_booking(admin, b1.booking_id)

    with pytest.raises(ConflictError):
        ctx.booking_service.create_booking(customer, 1, start, end, "DL-998877")

    b2 = ctx.booking_service.create_booking(customer, 2, start, end, "DL-998877")
    assert b2.booking_id is not None
    cancelled = ctx.booking_service.cancel_booking(customer, b2.booking_id)
    assert cancelled.status == BookingStatus.CANCELLED
