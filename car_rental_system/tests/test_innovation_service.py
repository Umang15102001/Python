"""Tests for Task 2 Innovative Features: Recommender, Telemetry, & Waitlist."""

from __future__ import annotations

from datetime import date, timedelta

from src.app_context import AppContext
from src.models.enums import CarCategory
from src.models.user import Admin, Customer


def test_smart_recommender_ranks_eco_and_budget_matches(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Verify Smart Vehicle Recommender filters by duration/budget and scores eco vehicles."""
    ctx, _admin, customer = seeded_ctx
    recs = ctx.innovation_service.recommend_cars(
        customer=customer,
        trip_days=3,
        max_daily_budget=125.0,
        preferred_category=CarCategory.ELECTRIC,
        prioritize_eco=True,
    )
    assert len(recs) == 2
    assert recs[0].car.make == "Tesla"
    assert recs[0].match_score > recs[1].match_score


def test_telemetry_maintenance_and_waitlist_notification_flow(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Verify odometer telemetry triggers maintenance alert and service clears waitlist."""
    ctx, admin, customer = seeded_ctx
    start = date.today() + timedelta(days=1)
    end = start + timedelta(days=1)

    # Book Car #1 (mileage 12000, last_service 10000, interval 10000 -> due at 20000)
    booking = ctx.booking_service.create_booking(customer, 1, start, end, "DL-998877")
    assert booking.booking_id is not None
    ctx.booking_service.approve_booking(admin, booking.booking_id)

    # Customer joins waitlist while car is unavailable
    ctx.innovation_service.join_waitlist(customer, 1)
    assert len(ctx.innovation_service.list_waitlist(customer)) == 1

    # Return trip pushes odometer past 20,000 km -> triggers MAINTENANCE_ALERT
    ctx.booking_service.complete_booking(admin, booking.booking_id, trip_mileage_added=8500)
    car = ctx.car_service.get_car(1)
    assert car.needs_maintenance
    assert not car.is_bookable()

    admin_alerts = ctx.innovation_service.get_notifications(admin)
    assert any("Telemetry Alert" in a.message for a in admin_alerts)

    # Admin completes service -> emits CAR_AVAILABLE -> waitlist customer notified
    serviced = ctx.innovation_service.complete_maintenance(admin, 1)
    assert not serviced.needs_maintenance
    assert serviced.is_bookable()

    cust_notifs = ctx.innovation_service.get_notifications(customer)
    assert any("Waitlisted vehicle" in n.message for n in cust_notifs)
    assert len(ctx.innovation_service.list_waitlist(customer)) == 0
