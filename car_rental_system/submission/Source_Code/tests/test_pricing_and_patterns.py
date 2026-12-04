"""Tests for Singleton, Factory Method, Strategy pricing, and Observer patterns."""

from __future__ import annotations

from datetime import date

from src.app_context import AppContext
from src.models.car import Car
from src.models.enums import CarCategory, UserRole
from src.models.user import Admin, Customer
from src.patterns.db_manager import DatabaseManager
from src.patterns.pricing_strategy import SmartDynamicPricingStrategy, StandardPricingStrategy
from src.patterns.user_factory import UserFactory


def test_database_manager_is_singleton(ctx: AppContext) -> None:
    """Verify repeated instantiations return the exact same Singleton object."""
    db_a = DatabaseManager.get_instance()
    db_b = DatabaseManager()
    assert db_a is db_b
    assert db_a is ctx.db_manager


def test_user_factory_creates_role_subclasses() -> None:
    """Verify Factory Method instantiates distinct Customer and Admin subclasses."""
    cust = UserFactory.create_user(
        UserRole.CUSTOMER,
        {"username": "cust_one", "email": "c1@x.com", "password_hash": "h", "salt": "s"},
    )
    adm = UserFactory.create_user(
        UserRole.ADMIN,
        {"username": "adm_one", "email": "a1@x.com", "password_hash": "h", "salt": "s"},
    )
    assert isinstance(cust, Customer)
    assert isinstance(adm, Admin)


def test_seed_initial_data_populates_demo_accounts_and_fleet() -> None:
    """Verify seed_initial_data populates idempotent demo users and fleet."""
    from src.app_context import build_app_context

    DatabaseManager.reset_instance()
    seeded = build_app_context(db_path=":memory:", seed=True)
    assert seeded.user_repo.count_users() == 2
    assert seeded.car_repo.count_cars() == 6
    admin = seeded.auth_service.login("admin", "AdminPassword123!")
    assert isinstance(admin, Admin)
    DatabaseManager.reset_instance()


def test_pricing_strategies_compute_expected_fees() -> None:
    """Verify Standard vs SmartDynamic pricing strategy itemized fee math."""
    car = Car(
        make="Toyota",
        model="Camry",
        year=2024,
        mileage=1000,
        available_now=True,
        min_rent_period=1,
        max_rent_period=30,
        daily_rate=100.0,
        category=CarCategory.SEDAN,
    )
    # Mon-Wed (3 weekdays, no weekend surge)
    std = StandardPricingStrategy().calculate_fee(
        car,
        date(2026, 12, 7),
        date(2026, 12, 9),
        add_ons=["GPS Navigation"],
    )
    assert std.base_fee == 300.0
    assert std.add_on_fee == 30.0
    assert std.tax_amount == 49.5
    assert std.total_fee == 379.5

    # 7-day rental with weekend days + loyalty discount
    dyn = SmartDynamicPricingStrategy().calculate_fee(
        car,
        date(2026, 12, 7),
        date(2026, 12, 13),
        customer_loyalty_points=150,
    )
    assert dyn.duration_days == 7
    assert dyn.dynamic_adjustment > 0
    assert dyn.discount_amount > 0
