"""Shared pytest fixtures providing isolated in-memory databases per test."""

from __future__ import annotations

from collections.abc import Generator

import pytest

from src.app_context import AppContext, build_app_context
from src.models.enums import CarCategory, UserRole
from src.models.user import Admin, Customer
from src.patterns.db_manager import DatabaseManager


@pytest.fixture
def ctx() -> Generator[AppContext, None, None]:
    """Provide a clean, isolated AppContext backed by an in-memory SQLite DB."""
    DatabaseManager.reset_instance()
    context = build_app_context(db_path=":memory:", seed=False)
    yield context
    DatabaseManager.reset_instance()


@pytest.fixture
def seeded_ctx(ctx: AppContext) -> tuple[AppContext, Admin, Customer]:
    """Provide an AppContext with one Admin, one Customer, and two sample cars."""
    admin = ctx.auth_service.register_user(
        username="admin1",
        email="admin1@example.com",
        password="AdminPassword1!",
        role=UserRole.ADMIN,
        full_name="Alice Admin",
        staff_id="ADM-100",
    )
    customer = ctx.auth_service.register_user(
        username="cust1",
        email="cust1@example.com",
        password="CustomerPass1!",
        role=UserRole.CUSTOMER,
        full_name="Bob Customer",
        driver_license="DL-998877",
        phone="021-555-0100",
    )
    assert isinstance(admin, Admin)
    assert isinstance(customer, Customer)

    ctx.car_service.add_car(
        actor=admin,
        make="Toyota",
        model="Corolla",
        year=2024,
        mileage=12000,
        available_now=True,
        min_rent_period=1,
        max_rent_period=14,
        daily_rate=80.0,
        category=CarCategory.ECONOMY,
        fuel_type="Hybrid",
        eco_score=90,
        last_service_mileage=10000,
    )
    ctx.car_service.add_car(
        actor=admin,
        make="Tesla",
        model="Model 3",
        year=2025,
        mileage=5000,
        available_now=True,
        min_rent_period=2,
        max_rent_period=21,
        daily_rate=120.0,
        category=CarCategory.ELECTRIC,
        fuel_type="Electric",
        eco_score=99,
        last_service_mileage=0,
    )
    return ctx, admin, customer
