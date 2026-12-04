"""User hierarchy demonstrating abstraction, inheritance, and encapsulation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from src.exceptions import ValidationError
from src.models.enums import UserRole


class User(ABC):
    """Abstract base class representing a system user with role-based privileges."""

    def __init__(
        self,
        username: str,
        email: str,
        password_hash: str,
        salt: str,
        role: UserRole,
        full_name: str = "",
        user_id: int | None = None,
        created_at: str | None = None,
    ) -> None:
        self._user_id = user_id
        self.username = username
        self.email = email
        self._password_hash = password_hash
        self._salt = salt
        self._role = role
        self._full_name = full_name.strip() or username.strip()
        self._created_at = created_at or datetime.now().isoformat(timespec="seconds")

    @property
    def user_id(self) -> int | None:
        """Return the persistent user identifier."""
        return self._user_id

    @user_id.setter
    def user_id(self, value: int) -> None:
        self._user_id = value

    @property
    def username(self) -> str:
        """Return the unique account username."""
        return self._username

    @username.setter
    def username(self, value: str) -> None:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        self._username = cleaned

    @property
    def email(self) -> str:
        """Return the validated user email address."""
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        cleaned = value.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValidationError("Please enter a valid email address.")
        self._email = cleaned

    @property
    def password_hash(self) -> str:
        """Return the PBKDF2-HMAC password digest."""
        return self._password_hash

    @property
    def salt(self) -> str:
        """Return the hexadecimal cryptographic salt."""
        return self._salt

    @property
    def role(self) -> UserRole:
        """Return the immutable role assigned to this user."""
        return self._role

    @property
    def full_name(self) -> str:
        """Return the display name of the user."""
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        self._full_name = value.strip() or self._username

    @property
    def created_at(self) -> str:
        """Return the ISO-8601 timestamp when the account was created."""
        return self._created_at

    @abstractmethod
    def get_permissions(self) -> tuple[str, ...]:
        """Return the tuple of capability identifiers granted to this user role."""

    def has_permission(self, permission: str) -> bool:
        """Check whether the user holds a given permission."""
        return permission in self.get_permissions()


class Customer(User):
    """Customer user capable of browsing cars, placing bookings, and joining waitlists."""

    def __init__(
        self,
        username: str,
        email: str,
        password_hash: str,
        salt: str,
        full_name: str = "",
        driver_license: str = "",
        phone: str = "",
        loyalty_points: int = 0,
        user_id: int | None = None,
        created_at: str | None = None,
    ) -> None:
        super().__init__(
            username=username,
            email=email,
            password_hash=password_hash,
            salt=salt,
            role=UserRole.CUSTOMER,
            full_name=full_name,
            user_id=user_id,
            created_at=created_at,
        )
        self._driver_license = driver_license.strip()
        self._phone = phone.strip()
        self._loyalty_points = max(0, loyalty_points)

    @property
    def driver_license(self) -> str:
        """Return the customer's driver license number."""
        return self._driver_license

    @driver_license.setter
    def driver_license(self, value: str) -> None:
        self._driver_license = value.strip()

    @property
    def phone(self) -> str:
        """Return the customer's contact phone number."""
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        self._phone = value.strip()

    @property
    def loyalty_points(self) -> int:
        """Return accumulated customer loyalty points."""
        return self._loyalty_points

    @loyalty_points.setter
    def loyalty_points(self, value: int) -> None:
        if value < 0:
            raise ValidationError("Loyalty points cannot be negative.")
        self._loyalty_points = value

    def get_permissions(self) -> tuple[str, ...]:
        """Return permissions restricted to customer self-service operations."""
        return (
            "car:view",
            "booking:create",
            "booking:view_own",
            "booking:cancel_own",
            "waitlist:join",
            "recommender:use",
        )


class Admin(User):
    """Administrator user with privileges to manage fleet records and rental bookings."""

    def __init__(
        self,
        username: str,
        email: str,
        password_hash: str,
        salt: str,
        full_name: str = "",
        staff_id: str = "ADM-001",
        department: str = "Fleet Operations",
        user_id: int | None = None,
        created_at: str | None = None,
    ) -> None:
        super().__init__(
            username=username,
            email=email,
            password_hash=password_hash,
            salt=salt,
            role=UserRole.ADMIN,
            full_name=full_name,
            user_id=user_id,
            created_at=created_at,
        )
        self._staff_id = staff_id.strip() or "ADM-001"
        self._department = department.strip() or "Fleet Operations"

    @property
    def staff_id(self) -> str:
        """Return the administrator's internal staff code."""
        return self._staff_id

    @property
    def department(self) -> str:
        """Return the administrator's operational department."""
        return self._department

    def get_permissions(self) -> tuple[str, ...]:
        """Return administrative privileges for fleet and booking management."""
        return (
            "car:view",
            "car:create",
            "car:update",
            "car:delete",
            "booking:view_all",
            "booking:approve",
            "booking:reject",
            "booking:complete",
            "telemetry:manage",
        )
