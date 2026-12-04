"""Tests for Admin Car Management CRUD and Customer browsing/filtering."""

from __future__ import annotations

import pytest

from src.app_context import AppContext
from src.exceptions import ConflictError, ValidationError
from src.models.enums import CarCategory
from src.models.user import Admin, Customer


def test_admin_add_update_delete_car(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Verify full admin CRUD lifecycle on car records."""
    ctx, admin, _customer = seeded_ctx
    added = ctx.car_service.add_car(
        actor=admin,
        make="Mazda",
        model="3",
        year=2024,
        mileage=5000,
        available_now=True,
        min_rent_period=1,
        max_rent_period=20,
        daily_rate=75.0,
        category=CarCategory.SEDAN,
    )
    assert added.car_id is not None

    updated = ctx.car_service.update_car(
        actor=admin,
        car_id=added.car_id,
        make="Mazda",
        model="3 Touring",
        year=2024,
        mileage=5500,
        available_now=False,
        min_rent_period=2,
        max_rent_period=15,
        daily_rate=82.0,
        category=CarCategory.SEDAN,
        fuel_type="Petrol",
        eco_score=80,
    )
    assert updated.model == "3 Touring"
    assert not updated.available_now
    assert updated.min_rent_period == 2

    ctx.car_service.delete_car(admin, added.car_id)
    assert len(ctx.car_service.list_cars()) == 2


def test_car_rent_period_validation_and_search(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Validate min/max rent period bounds and filtered car searches."""
    ctx, admin, _customer = seeded_ctx
    with pytest.raises(ValidationError):
        ctx.car_service.add_car(
            actor=admin,
            make="Bad",
            model="Bounds",
            year=2024,
            mileage=100,
            available_now=True,
            min_rent_period=10,
            max_rent_period=5,
            daily_rate=50.0,
        )

    electric_cars = ctx.car_service.list_cars(only_available=True, category="Electric")
    assert len(electric_cars) == 1
    assert electric_cars[0].make == "Tesla"


def test_cannot_delete_car_with_approved_booking(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Prevent deleting a car that currently has an approved reservation."""
    from datetime import date, timedelta

    ctx, admin, customer = seeded_ctx
    start = date.today() + timedelta(days=1)
    end = start + timedelta(days=2)
    booking = ctx.booking_service.create_booking(customer, 1, start, end, "DL-998877")
    assert booking.booking_id is not None
    ctx.booking_service.approve_booking(admin, booking.booking_id)

    with pytest.raises(ConflictError):
        ctx.car_service.delete_car(admin, 1)
