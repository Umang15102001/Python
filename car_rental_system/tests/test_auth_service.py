"""Tests for user registration, authentication, and RBAC privileges."""

from __future__ import annotations

import pytest

from src.app_context import AppContext
from src.exceptions import AuthenticationError, AuthorizationError, ConflictError, ValidationError
from src.models.enums import UserRole
from src.models.user import Admin, Customer


def test_register_and_login_customer_and_admin(ctx: AppContext) -> None:
    """Verify both Customer and Admin roles register, hash passwords, and log in."""
    customer = ctx.auth_service.register_user(
        username="jdoe",
        email="jdoe@example.com",
        password="SecretPass1!",
        role=UserRole.CUSTOMER,
        full_name="Jane Doe",
        driver_license="NZ-12345",
    )
    admin = ctx.auth_service.register_user(
        username="ops_admin",
        email="ops@example.com",
        password="AdminPass1!",
        role=UserRole.ADMIN,
        full_name="Ops Manager",
    )
    assert isinstance(customer, Customer)
    assert isinstance(admin, Admin)
    assert customer.password_hash != "SecretPass1!"

    logged_in = ctx.auth_service.login("jdoe@example.com", "SecretPass1!")
    assert logged_in.user_id == customer.user_id
    assert logged_in.has_permission("booking:create")
    assert not logged_in.has_permission("car:delete")
    assert admin.has_permission("car:delete")


def test_duplicate_username_and_bad_password_rejected(ctx: AppContext) -> None:
    """Ensure duplicate accounts and invalid credentials raise domain exceptions."""
    ctx.auth_service.register_user("unique1", "u1@example.com", "Password123!")
    with pytest.raises(ConflictError):
        ctx.auth_service.register_user("unique1", "u2@example.com", "Password123!")
    with pytest.raises(AuthenticationError):
        ctx.auth_service.login("unique1", "WrongPassword")
    with pytest.raises(ValidationError):
        ctx.auth_service.register_user("ab", "invalid-email", "123")


def test_customer_cannot_perform_admin_car_actions(
    seeded_ctx: tuple[AppContext, Admin, Customer],
) -> None:
    """Enforce RBAC so customers are blocked from adding/deleting cars."""
    ctx, _admin, customer = seeded_ctx
    with pytest.raises(AuthorizationError):
        ctx.car_service.add_car(
            actor=customer,
            make="Ford",
            model="Focus",
            year=2023,
            mileage=1000,
            available_now=True,
            min_rent_period=1,
            max_rent_period=10,
            daily_rate=60.0,
        )
    with pytest.raises(AuthorizationError):
        ctx.car_service.delete_car(customer, 1)
