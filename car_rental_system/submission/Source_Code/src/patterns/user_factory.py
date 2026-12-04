"""Factory Method pattern: Decoupled creation of role-specific User subclasses."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.exceptions import ValidationError
from src.models.enums import UserRole
from src.models.user import Admin, Customer, User


class UserCreator(ABC):
    """Abstract creator declaring the factory method for User instantiation."""

    @abstractmethod
    def create(self, data: dict[str, Any]) -> User:
        """Instantiate and return a concrete User subclass."""


class CustomerCreator(UserCreator):
    """Concrete creator producing Customer instances."""

    def create(self, data: dict[str, Any]) -> Customer:
        """Create a Customer entity from normalized payload fields."""
        return Customer(
            username=data["username"],
            email=data["email"],
            password_hash=data["password_hash"],
            salt=data["salt"],
            full_name=data.get("full_name", ""),
            driver_license=data.get("driver_license", ""),
            phone=data.get("phone", ""),
            loyalty_points=int(data.get("loyalty_points", 0)),
            user_id=data.get("user_id"),
            created_at=data.get("created_at"),
        )


class AdminCreator(UserCreator):
    """Concrete creator producing Admin instances."""

    def create(self, data: dict[str, Any]) -> Admin:
        """Create an Admin entity from normalized payload fields."""
        return Admin(
            username=data["username"],
            email=data["email"],
            password_hash=data["password_hash"],
            salt=data["salt"],
            full_name=data.get("full_name", ""),
            staff_id=data.get("staff_id", "ADM-001"),
            department=data.get("department", "Fleet Operations"),
            user_id=data.get("user_id"),
            created_at=data.get("created_at"),
        )


class UserFactory:
    """Registry-backed Factory dispatcher mapping UserRole values to creators."""

    _creators: dict[UserRole, UserCreator] = {
        UserRole.CUSTOMER: CustomerCreator(),
        UserRole.ADMIN: AdminCreator(),
    }

    @classmethod
    def create_user(cls, role: UserRole | str, data: dict[str, Any]) -> User:
        """Create the appropriate User subclass for the requested role."""
        resolved_role = role if isinstance(role, UserRole) else UserRole(str(role).lower())
        creator = cls._creators.get(resolved_role)
        if creator is None:
            raise ValidationError(f"Unsupported user role: {role}")
        return creator.create(data)
